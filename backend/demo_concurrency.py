"""
Concurrency Demo — Race Condition Handling
==========================================
Simulates multiple kiosks simultaneously requesting a parking spot
for the same airline. Uses asyncio.gather() so all coroutines run
concurrently on the same event loop — exactly how FastAPI handles it.
Connects directly to MongoDB (no server needed).

One engine is shared across all kiosk coroutines (mirroring FastAPI's
shared DB connection pool). Data is loaded once, then all kiosks race
on the atomic claim step.

Requirements:
  - backend/.env must exist with MONGODB_URI and DB_NAME
  - Parking lots, airlines, and gates must be seeded in the DB

Usage:
  python demo_concurrency.py
  python demo_concurrency.py --kiosks 5 --airline "Korean Air" --floor 1
"""

import argparse
import asyncio
import os
import sys
import time
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR / "class"))

from dotenv import load_dotenv
load_dotenv(BACKEND_DIR / ".env")

DB_NAME = os.getenv("DB_NAME", "parkingLotDB")
AIRLINE_COLLECTION = os.getenv("AIRLINE_COLLECTION_NAME", "airlines")
GATE_COLLECTION = os.getenv("GATE_COLLECTION_NAME", "gates")
PARKING_COLLECTION = os.getenv("COLLECTION_NAME", "parkingLotCollection")

from parking_spot_assign_engine import ParkingSpotAssignEngine


async def kiosk_assign(kiosk_id: int, airline: str, floor: int, engine: ParkingSpotAssignEngine, event: asyncio.Event):
    # Wait until all kiosks are ready — then all fire at once
    await event.wait()
    sent_at = time.perf_counter()

    try:
        lot = await engine._assign_with_retry(airline, floor, DB_NAME, PARKING_COLLECTION)
        elapsed = time.perf_counter() - sent_at
        if lot:
            return {
                "kiosk": kiosk_id,
                "lot_id": lot.id,
                "location": lot.location,
                "elapsed_ms": round(elapsed * 1000, 1),
                "status": "ok",
            }
        return {"kiosk": kiosk_id, "status": "error", "detail": "No available spot found"}
    except Exception as e:
        return {"kiosk": kiosk_id, "status": "error", "detail": str(e)}


async def run_demo(num_kiosks: int, airline: str, floor: int):
    print(f"\n{'='*57}")
    print(f"  Concurrency Demo — Direct DB Connection")
    print(f"  {num_kiosks} kiosks  |  Airline: {airline}  |  Floor: {floor}")
    print(f"{'='*57}")

    # One shared engine — mirrors FastAPI's shared DB connection pool
    engine = ParkingSpotAssignEngine()
    print("  Loading data from MongoDB...", end=" ", flush=True)
    await engine.airline_controller.load_airlines_from_db(DB_NAME, AIRLINE_COLLECTION)
    await engine.gate_controller.load_gates_from_db(DB_NAME, GATE_COLLECTION)
    await engine.parking_controller.load_parking_lots_from_db(DB_NAME, PARKING_COLLECTION)
    available = len(engine.parking_controller.get_available_lots())
    print(f"done ({available} available lots on all floors)\n")

    print(f"  Launching {num_kiosks} coroutines simultaneously...\n")

    # All coroutines block here until the event fires — releasing them all at once
    start_event = asyncio.Event()

    tasks = [
        kiosk_assign(i + 1, airline, floor, engine, start_event)
        for i in range(num_kiosks)
    ]

    gathered = asyncio.gather(*tasks)
    start_event.set()
    results = await gathered

    results = sorted(results, key=lambda r: r["kiosk"])

    print(f"  {'Kiosk':<8} {'Lot ID':<10} {'Location':<18} {'Time (ms)':<12} Status")
    print(f"  {'-'*57}")
    for r in results:
        if r["status"] == "ok":
            print(
                f"  {r['kiosk']:<8} {r['lot_id']:<10} {str(r['location']):<18} "
                f"{r['elapsed_ms']:<12} assigned"
            )
        else:
            print(f"  {r['kiosk']:<8} {'—':<10} {'—':<18} {'—':<12} FAILED: {r['detail']}")

    ok = [r for r in results if r["status"] == "ok"]
    lot_ids = [r["lot_id"] for r in ok]
    unique = len(set(lot_ids)) == len(lot_ids)

    print(f"\n  Assigned lot IDs : {lot_ids}")
    if unique:
        print(f"  ✓ All {len(ok)} kiosks got UNIQUE spots — race condition handled correctly.")
    else:
        dupes = [lid for lid, count in Counter(lot_ids).items() if count > 1]
        print(f"  ✗ DUPLICATE assignments detected: {dupes} — race condition NOT handled!")
    print(f"{'='*57}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Concurrency demo for ASAP parking system")
    parser.add_argument("--kiosks", type=int, default=4, help="Number of simultaneous kiosks")
    parser.add_argument("--airline", type=str, default="Korean Air", help="Airline name")

    
    parser.add_argument("--floor", type=int, default=1, help="Floor level")
    args = parser.parse_args()

    asyncio.run(run_demo(args.kiosks, args.airline, args.floor))
