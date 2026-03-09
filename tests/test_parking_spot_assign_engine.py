from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from parking_spot_assign_engine import ParkingSpotAssignEngine
from parking_lot import ParkingLot


def _make_engine_with_airline(airline_name: str, airline_x: float, airline_y: float, zone: str):
    """Helper: create engine with one airline and a grid of parking lots in that zone."""
    engine = ParkingSpotAssignEngine()
    engine.airline_controller.add_airline(airline_name, airline_x, airline_y, zone)
    return engine


# ── find_the_closest_parking_lot_to_the_destination ──────────────────────────

def test_returns_closest_spot_in_same_zone():
    """Among multiple available spots in the same zone, the geometrically closest is returned."""
    engine = _make_engine_with_airline("Korean Air", 0, 0, "A")

    # Three Zone-A spots at different distances from (0,0)
    near = ParkingLot(1, 1, 1, "A", True)   # distance ≈ 1.41
    mid  = ParkingLot(1, 3, 3, "A", True)   # distance ≈ 4.24
    far  = ParkingLot(1, 5, 5, "A", True)   # distance ≈ 7.07
    engine.parking_controller.parking_lots = [far, mid, near]  # shuffled order

    result = engine.find_the_closest_parking_lot_to_the_destination("Korean Air", 1)

    assert result is near


def test_ignores_spots_in_different_zone():
    """Spots in other zones are not considered even if they are closer."""
    engine = _make_engine_with_airline("Korean Air", 0, 0, "A")

    zone_b_close = ParkingLot(1, 0, 1, "B", True)  # very close but wrong zone
    zone_a_far   = ParkingLot(1, 5, 5, "A", True)  # far but correct zone
    engine.parking_controller.parking_lots = [zone_b_close, zone_a_far]

    result = engine.find_the_closest_parking_lot_to_the_destination("Korean Air", 1)

    assert result is zone_a_far


def test_ignores_occupied_spots_in_zone():
    """Occupied spots in the correct zone are skipped."""
    engine = _make_engine_with_airline("Korean Air", 0, 0, "A")

    occupied = ParkingLot(1, 1, 1, "A", False)  # closest but occupied
    available = ParkingLot(1, 3, 3, "A", True)
    engine.parking_controller.parking_lots = [occupied, available]

    result = engine.find_the_closest_parking_lot_to_the_destination("Korean Air", 1)

    assert result is available


def test_returns_none_when_airline_not_found():
    engine = ParkingSpotAssignEngine()
    engine.parking_controller.parking_lots = [ParkingLot(1, 0, 0, "A", True)]

    result = engine.find_the_closest_parking_lot_to_the_destination("Unknown Airline", 1)

    assert result is None


def test_returns_none_when_no_available_lots():
    engine = _make_engine_with_airline("Korean Air", 0, 0, "A")
    engine.parking_controller.parking_lots = []

    result = engine.find_the_closest_parking_lot_to_the_destination("Korean Air", 1)

    assert result is None


def test_returns_none_when_all_zone_spots_occupied():
    """Returns None if all spots in the airline's zone are occupied."""
    engine = _make_engine_with_airline("Korean Air", 0, 0, "A")
    engine.parking_controller.parking_lots = [
        ParkingLot(1, 1, 1, "A", False),
        ParkingLot(1, 2, 2, "A", False),
    ]

    result = engine.find_the_closest_parking_lot_to_the_destination("Korean Air", 1)

    assert result is None


# ── assign_spot_to_destination ────────────────────────────────────────────────

def test_assign_marks_spot_as_unavailable():
    """After assignment the spot must be marked unavailable (is_available=False)."""
    engine = _make_engine_with_airline("Korean Air", 0, 0, "A")
    spot = ParkingLot(1, 1, 1, "A", True)
    engine.parking_controller.parking_lots = [spot]

    engine.assign_spot_to_destination("Korean Air", 1)

    assert spot.is_available is False


def test_assign_picks_closest_and_marks_it_unavailable():
    """assign_spot_to_destination selects the closest spot and makes it unavailable."""
    engine = _make_engine_with_airline("Korean Air", 0, 0, "A")

    near = ParkingLot(1, 1, 1, "A", True)
    far  = ParkingLot(1, 5, 5, "A", True)
    engine.parking_controller.parking_lots = [far, near]

    engine.assign_spot_to_destination("Korean Air", 1)

    assert near.is_available is False
    assert far.is_available is True   # far spot untouched


def test_assign_does_nothing_when_airline_not_found(capsys):
    engine = ParkingSpotAssignEngine()
    spot = ParkingLot(1, 1, 1, "A", True)
    engine.parking_controller.parking_lots = [spot]

    engine.assign_spot_to_destination("Ghost Airline", 1)

    assert spot.is_available is True
    assert "not found" in capsys.readouterr().out.lower()


def test_assign_does_nothing_when_no_spots_available(capsys):
    engine = _make_engine_with_airline("Korean Air", 0, 0, "A")
    engine.parking_controller.parking_lots = []

    engine.assign_spot_to_destination("Korean Air", 1)

    assert "no available" in capsys.readouterr().out.lower()


def test_assign_second_closest_after_first_is_taken():
    """Assigning twice should pick the next closest spot on the second call."""
    engine = _make_engine_with_airline("Korean Air", 0, 0, "A")

    near = ParkingLot(1, 1, 1, "A", True)
    far  = ParkingLot(1, 3, 3, "A", True)
    engine.parking_controller.parking_lots = [near, far]

    engine.assign_spot_to_destination("Korean Air", 1)   # takes 'near'
    engine.assign_spot_to_destination("Korean Air", 1)   # should take 'far'

    assert near.is_available is False
    assert far.is_available is False
