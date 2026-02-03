from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from parking_controller import ParkingController
from parking_lot import ParkingLot


def test_update_a_spot_occupied_sets_unavailable():
    controller = ParkingController()
    lot = ParkingLot(1, 2, 3, "A", True)
    controller.parking_lots = [lot]

    controller.update_a_spot_occupied(2, 3, True)

    assert lot.is_available is False


def test_update_a_spot_occupied_sets_available():
    controller = ParkingController()
    lot = ParkingLot(1, 2, 3, "A", False)
    controller.parking_lots = [lot]

    controller.update_a_spot_occupied(2, 3, False)

    assert lot.is_available is True


def test_update_a_spot_occupied_not_found_prints_message(capsys):
    controller = ParkingController()
    controller.parking_lots = [ParkingLot(1, 0, 0, "A", True)]

    controller.update_a_spot_occupied(1, 1, True)

    out = capsys.readouterr().out.strip()
    assert out == "Parking lot not found."
