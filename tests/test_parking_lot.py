from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from parking_lot import ParkingLot


def test_init_sets_location_and_default_available():
    lot = ParkingLot(1, 3, 4, "A")

    assert lot.parking_floor_level == 1
    assert lot.location == (3, 4)
    assert lot.zone == "A"
    assert lot.is_available is True
    assert lot.id == 134


def test_init_sets_availability_when_provided():
    lot = ParkingLot(2, 1, 2, "B", False)

    assert lot.parking_floor_level == 2
    assert lot.location == (1, 2)
    assert lot.zone == "B"
    assert lot.is_available is False
    assert lot.id == 212


def test_get_lot_location_returns_location():
    lot = ParkingLot(1, 5, 6, "C")

    assert lot.get_lot_location() == (5, 6)
