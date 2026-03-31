import os
import time
from pathlib import Path
import sys
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from controller.parking_controller import ParkingController
from controller.airline_controller import AirlineController
from controller.gate_controller import GateController
from parking_spot_assign_engine import ParkingSpotAssignEngine

# store last assigned airline in memory for UI effect
last_assigned_airline = None
last_assigned_timestamp = None

load_dotenv()
DB_NAME = os.getenv("DB_NAME") or "parkingLotDB"
COLLECTION_NAME = os.getenv("COLLECTION_NAME") or "parkingLotCollection"
AIRLINE_COLLECTION_NAME = os.getenv("AIRLINE_COLLECTION_NAME") or "airlines"
GATE_COLLECTION_NAME = os.getenv("GATE_COLLECTION_NAME") or "gates"

app = FastAPI(title="Smart Parking API")

origins = ["http://localhost:5174", "http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health_check():
    return {"status": "ok", "message": "API is running"}


class AssignParkingSpotRequest(BaseModel):
    floor_level: int
    ariline: Optional[str] = None
    airline: Optional[str] = None


class GenerateParkingLotsRequest(BaseModel):
    rows: int = 5
    columns: int = 5
    floors: int = 2
    replace_existing: bool = True


@app.post("/generate_parking_lots")
async def generate_parking_lots(payload: Optional[GenerateParkingLotsRequest] = None):
    if payload is None:
        payload = GenerateParkingLotsRequest()
    if payload.rows < 1 or payload.columns < 1 or payload.floors < 1:
        raise HTTPException(status_code=400, detail="rows, columns, and floors must all be >= 1")
    try:
        controller = ParkingController()
        if payload.replace_existing:
            await controller.delete_all_parking_lots(DB_NAME, COLLECTION_NAME)
        controller.generate_parking_lots_multi_floor(payload.rows, payload.columns, payload.floors)
        result = await controller.save_parking_lots_to_mongodb(DB_NAME, COLLECTION_NAME)
        lots_summary = [
            {
                "lot_id": lot.id,
                "floor": lot.parking_floor_level,
                "location": {"x": lot.location[0], "y": lot.location[1]},
                "is_available": lot.is_available,
            }
            for lot in controller.get_current_parking_lots()
        ]
        return {
            "success": True,
            "inserted_count": result["inserted_count"],
            "rows": payload.rows,
            "columns": payload.columns,
            "floors": payload.floors,
            "database": DB_NAME,
            "collection": COLLECTION_NAME,
            "parking_lots": lots_summary,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to generate parking lots: {exc}")


@app.get("/get_all_parking_lots_db")
async def get_all_parking_lots_db(limit: int = 1000):
    if limit < 1:
        raise HTTPException(status_code=400, detail="limit must be >= 1")
    try:
        return await ParkingController().get_all_parking_lots(DB_NAME, COLLECTION_NAME, limit)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch {DB_NAME}.{COLLECTION_NAME}: {exc}")


@app.patch("/parking_lots/{lot_id}/{is_available}/availability")
async def update_parking_lot_occupancy(lot_id: int, is_available: bool):
    try:
        result = await ParkingController().update_lot_availability(DB_NAME, COLLECTION_NAME, lot_id, is_available)
        if result is None:
            raise HTTPException(
                status_code=404,
                detail=f"Lot with lot_id={lot_id} not found in {DB_NAME}.{COLLECTION_NAME}",
            )
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to update lot occupancy for lot_id={lot_id}: {exc}")


@app.delete("/remove_all_parking_lots")
async def remove_all_parking_lots():
    try:
        result = await ParkingController().delete_all_parking_lots(DB_NAME, COLLECTION_NAME)
        return {
            "success": True,
            "deleted_count": result["deleted_count"],
            "database": DB_NAME,
            "collection": COLLECTION_NAME,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to delete documents: {exc}")
    

@app.post("/update_all_parking_lots_availability")
async def update_all_parking_lots_availability(is_available: bool):
    try:
        result = await ParkingController().update_all_parking_lots_availability(DB_NAME, COLLECTION_NAME, is_available)
        return {
            "success": True,
            "matched_count": result["matched_count"],   
            "modified_count": result["modified_count"],
            "new_availability": is_available,
            "database": DB_NAME,
            "collection": COLLECTION_NAME,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to update availability for all parking lots: {exc}")


@app.post("/assign_parking_spot")
async def assign_parking_spot(payload: AssignParkingSpotRequest):
    floor_level = payload.floor_level
    airline = payload.airline or payload.ariline
    if not airline:
        raise HTTPException(
            status_code=422,
            detail="Missing airline. Provide 'ariline' (frontend) or 'airline'.",
        )

    engine = ParkingSpotAssignEngine()
    print(f"Received request to assign parking spot for floor_level={floor_level}, airline={airline}")
    assigned_parking_lot = await engine.assign_spot_to_destination(
        airline, floor_level, DB_NAME, AIRLINE_COLLECTION_NAME, GATE_COLLECTION_NAME, COLLECTION_NAME
    )
    if assigned_parking_lot:
        global last_assigned_airline, last_assigned_timestamp
        last_assigned_airline = airline
        last_assigned_timestamp = time.time()

        print(f"Assigned parking lot: ID {assigned_parking_lot.id}, Location {assigned_parking_lot.get_lot_location()}")
        return {
            "success": True,
            "assigned_parking_lot": {
                "id": assigned_parking_lot.id,
                "floor_level": assigned_parking_lot.parking_floor_level,
                "location": assigned_parking_lot.get_lot_location(),
            },
        }
    else:
        print("No available parking spot found.")
        raise HTTPException(status_code=404, detail="No available parking spot found for the destination.")

@app.get("/last_assigned")
async def get_last_assigned():
    return {"airline": last_assigned_airline, "timestamp": last_assigned_timestamp}

@app.post("/generate_airlines")
async def generate_airlines():
    try:
        result = await AirlineController().generate_airlines(
            db_name=DB_NAME,
            collection_name=AIRLINE_COLLECTION_NAME,
            replace_existing=True,
        )
        return {
            "success": True,
            "message": "Airlines generated successfully",
            "database": DB_NAME,
            "collection": AIRLINE_COLLECTION_NAME,
            "inserted_count": result["inserted_count"],
            "deleted_count": result["deleted_count"],
            "airlines": result["airlines"],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to generate airlines: {exc}") from exc


@app.delete("/remove_all_airlines")
async def remove_all_airlines():
    try:
        result = await AirlineController().delete_all_airlines(DB_NAME, AIRLINE_COLLECTION_NAME)
        return {
            "success": True,
            "deleted_count": result["deleted_count"],
            "database": DB_NAME,
            "collection": AIRLINE_COLLECTION_NAME,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to delete airlines: {exc}")


@app.get("/get_all_airlines_db")
async def get_all_airlines_db(limit: int = 1000):
    if limit < 1:
        raise HTTPException(status_code=400, detail="limit must be >= 1")
    try:
        return await AirlineController().get_all_airlines(DB_NAME, AIRLINE_COLLECTION_NAME, limit)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch {DB_NAME}.{AIRLINE_COLLECTION_NAME}: {exc}")


@app.post("/generate_gates")
async def generate_gates():
    try:
        result = await GateController().generate_gates(
            db_name=DB_NAME,
            collection_name=GATE_COLLECTION_NAME,
            replace_existing=True,
        )
        return {
            "success": True,
            "message": "Gates generated successfully",
            "database": DB_NAME,
            "collection": GATE_COLLECTION_NAME,
            "inserted_count": result["inserted_count"],
            "deleted_count": result["deleted_count"],
            "gates": result["gates"],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to generate gates: {exc}") from exc


@app.get("/get_all_gates_db")
async def get_all_gates_db(limit: int = 1000):
    if limit < 1:
        raise HTTPException(status_code=400, detail="limit must be >= 1")
    try:
        return await GateController().get_all_gates(DB_NAME, GATE_COLLECTION_NAME, limit)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch {DB_NAME}.{GATE_COLLECTION_NAME}: {exc}")


@app.get("/last_assigned")
async def get_last_assigned():
    from app.db import get_db
    db = get_db()
    col = db.client[DB_NAME][COLLECTION_NAME]
    doc = await col.find_one(
        {"is_available": False, "assigned_at": {"$exists": True}},
        sort=[("assigned_at", -1)],
    )
    if doc is None:
        raise HTTPException(status_code=404, detail="No assigned parking lot found.")
    return {
        "lot_id": doc.get("lot_id"),
        "airline": doc.get("assigned_airline"),
        "assigned_at": doc.get("assigned_at"),
        "location": doc.get("location"),
        "floor_level": doc.get("parking_floor_level"),
    }
    