"""
Tests for tie-breaking behavior in find_closest_parking_lot.

When two lots are equidistant from a gate, the one with the lower lot_id
should always be returned — regardless of the order lots appear in the list.

Gate B is at (x=2, y=-1).
Lots 110 (x=1, y=0) and 130 (x=3, y=0) are both √2 ≈ 1.414 away from Gate B.
Lot 110 has a lower ID, so it must always win.
"""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR / "class"))

from parking_spot_assign_engine import ParkingSpotAssignEngine
from parking_lot import ParkingLot
from gate import Gate
from air_line import Airline


def _make_engine_with_lots(lots: list) -> ParkingSpotAssignEngine:
    """Return an engine pre-seeded with given lots, Air Canada → Gate B."""
    engine = ParkingSpotAssignEngine()
    engine.parking_controller.parking_lots = lots
    engine.airline_controller.add_airline("Air Canada", "B")
    engine.gate_controller.add_gate("B", 1, 2, -1)
    return engine


def test_tie_broken_by_lower_lot_id_ascending_order():
    """Lots given in ascending ID order: 110 then 130 — expect 110."""
    lot_110 = ParkingLot(1, 1, 0)  # id=110, distance √2 from Gate B
    lot_130 = ParkingLot(1, 3, 0)  # id=130, distance √2 from Gate B

    engine = _make_engine_with_lots([lot_110, lot_130])
    result = engine.find_closest_parking_lot("Air Canada", 1)

    assert result is not None
    assert result.id == 110, f"Expected lot 110 to win tie, got {result.id}"


def test_tie_broken_by_lower_lot_id_reversed_order():
    """Lots given in reversed order: 130 then 110 — must still return 110."""
    lot_110 = ParkingLot(1, 1, 0)  # id=110
    lot_130 = ParkingLot(1, 3, 0)  # id=130

    engine = _make_engine_with_lots([lot_130, lot_110])
    result = engine.find_closest_parking_lot("Air Canada", 1)

    assert result is not None
    assert result.id == 110, f"Expected lot 110 to win tie regardless of order, got {result.id}"


def test_no_tie_returns_closest():
    """Sanity check: lot 120 (x=2, y=0, dist=1.0) beats both equidistant lots."""
    lot_110 = ParkingLot(1, 1, 0)  # dist √2
    lot_120 = ParkingLot(1, 2, 0)  # dist 1.0 — clearly closest
    lot_130 = ParkingLot(1, 3, 0)  # dist √2

    engine = _make_engine_with_lots([lot_110, lot_120, lot_130])
    result = engine.find_closest_parking_lot("Air Canada", 1)

    assert result is not None
    assert result.id == 120, f"Expected lot 120 as closest, got {result.id}"
