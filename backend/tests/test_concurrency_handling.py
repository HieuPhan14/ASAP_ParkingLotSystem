"""
Tests for race condition handling in assign_spot_to_destination.

Scenario: two kiosks simultaneously request the closest spot for the same airline.
The fix uses findOneAndUpdate with is_available:True as an atomic guard.
If the closest lot is claimed between our read and write, we retry with the next closest.
"""

from pathlib import Path
import sys
import asyncio
from unittest.mock import AsyncMock

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR / "class"))

from parking_spot_assign_engine import ParkingSpotAssignEngine
from parking_lot import ParkingLot


def _make_engine() -> ParkingSpotAssignEngine:
    """Return an engine pre-seeded with Korean Air → Gate A (2, 5) and three lots."""
    engine = ParkingSpotAssignEngine()
    # lots near Gate A (x=2, y=5): 124 dist=1.0, 114 dist=√2, 134 dist=√2
    engine.parking_controller.parking_lots = [
        ParkingLot(1, 2, 4),  # lot 124, dist=1.0 — closest
        ParkingLot(1, 1, 4),  # lot 114, dist=√2
        ParkingLot(1, 3, 4),  # lot 134, dist=√2
    ]
    engine.airline_controller.add_airline("Korean Air", "A")
    engine.gate_controller.add_gate("A", 1, 2, 5)
    return engine


def test_find_sorted_parking_lots_returns_closest_first():
    """find_sorted_parking_lots returns lots ordered by (distance, lot_id)."""
    engine = _make_engine()
    sorted_lots = engine.find_sorted_parking_lots("Korean Air", 1)

    assert sorted_lots is not None
    assert [lot.id for lot in sorted_lots] == [124, 114, 134]


def test_find_sorted_parking_lots_unknown_airline_returns_none():
    engine = _make_engine()
    result = engine.find_sorted_parking_lots("Unknown Airline", 1)
    assert result is None


def test_find_sorted_parking_lots_no_lots_returns_none():
    engine = _make_engine()
    engine.parking_controller.parking_lots = []
    result = engine.find_sorted_parking_lots("Korean Air", 1)
    assert result is None


def test_assign_retries_when_closest_lot_is_taken():
    """
    If lot 124 is claimed by another kiosk between our read and write,
    atomic_claim_lot returns None for 124 and we fall through to lot 114.
    """
    engine = _make_engine()

    # First call (lot 124) → None simulates another kiosk claimed it first
    # Second call (lot 114) → returns a doc simulating successful claim
    engine.parking_controller.atomic_claim_lot = AsyncMock(
        side_effect=[None, {"lot_id": 114, "is_available": False}]
    )

    result = asyncio.run(
        engine._assign_with_retry("Korean Air", 1, "db", "col")
    )

    assert result is not None
    assert result.id == 114
    assert engine.parking_controller.atomic_claim_lot.call_count == 2


def test_assign_returns_none_when_all_lots_taken():
    """If every lot is claimed before we can write, return None."""
    engine = _make_engine()

    engine.parking_controller.atomic_claim_lot = AsyncMock(return_value=None)

    result = asyncio.run(
        engine._assign_with_retry("Korean Air", 1, "db", "col")
    )

    assert result is None
    assert engine.parking_controller.atomic_claim_lot.call_count == 3


def test_assign_succeeds_on_first_try():
    """Happy path: closest lot is still free, claimed on first attempt."""
    engine = _make_engine()

    engine.parking_controller.atomic_claim_lot = AsyncMock(
        return_value={"lot_id": 124, "is_available": False}
    )

    result = asyncio.run(
        engine._assign_with_retry("Korean Air", 1, "db", "col")
    )

    assert result is not None
    assert result.id == 124
    assert engine.parking_controller.atomic_claim_lot.call_count == 1
