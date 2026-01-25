from pathlib import Path
import sys
    """
    Test suite for the ParkingController class.
    I have used AI to generate the test
    """
PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

try:
    from parking_controller import ParkingController
    from parking_lot import ParkingLot
except ImportError as e:
    print(f"Import error: {e}")
    print(f"BACKEND_DIR: {BACKEND_DIR}")
    print(f"sys.path: {sys.path}")
    raise


def test_init_starts_empty():
    controller = ParkingController()
    assert controller.parking_lots == []


def test_generate_parking_lots_creates_expected_locations():
    controller = ParkingController()
    controller.generate_parking_lots(2, 3)

    assert len(controller.parking_lots) == 6
    assert all(isinstance(lot, ParkingLot) for lot in controller.parking_lots)
    assert [lot.location for lot in controller.parking_lots] == [
        (0, 0),
        (1, 1),
        (2, 2),
        (0, 0),
        (1, 1),
        (2, 2),
    ]


def test_get_available_lots_filters_unavailable():
    controller = ParkingController()
    available_lot = ParkingLot(0, 0, True)
    unavailable_lot = ParkingLot(1, 1, False)
    controller.parking_lots = [available_lot, unavailable_lot]

    assert controller.get_available_lots() == [available_lot]


def test_display_lots_prints_status_and_locations(capsys):
    controller = ParkingController()
    controller.parking_lots = [
        ParkingLot(0, 0, True),
        ParkingLot(1, 1, False),
    ]

    controller.display_lots()
    out = capsys.readouterr().out

    assert out == (
        "Location: (0, 0), Status: Available\n"
        "Location from method: (0, 0), Status: Available\n"
        "Location: (1, 1), Status: Occupied\n"
        "Location from method: (1, 1), Status: Occupied\n"
    )
