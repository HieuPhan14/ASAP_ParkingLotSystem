import asyncio
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from parking_spot_assign_engine import ParkingSpotAssignEngine
from parking_lot import ParkingLot


# ── helpers ───────────────────────────────────────────────────────────────────

def _make_engine():
    """Engine pre-loaded with all 4 gates and 8 airlines (no DB).

    Gate layout (1 unit outside each grid edge, symmetric around center x=2,y=2):
        A (2, 5)  — right edge
        B (2, -1) — left edge
        C (-1, 2) — top edge
        D (5, 2)  — bottom edge
    """
    engine = ParkingSpotAssignEngine()

    engine.gate_controller.add_gate("A", 1, 2,  5)
    engine.gate_controller.add_gate("B", 1, 2, -1)
    engine.gate_controller.add_gate("C", 1, -1,  2)
    engine.gate_controller.add_gate("D", 1,  5,  2)

    engine.airline_controller.add_airline("Korean Air", "A")
    engine.airline_controller.add_airline("United", "A")
    engine.airline_controller.add_airline("Air Canada", "B")
    engine.airline_controller.add_airline("Lufthansa", "B")
    engine.airline_controller.add_airline("Delta", "C")
    engine.airline_controller.add_airline("JAL", "C")
    engine.airline_controller.add_airline("Canadian North", "D")
    engine.airline_controller.add_airline("Alaska Airlines", "D")

    return engine


def _lots(floor: int, coords: list[tuple[float, float]], available: bool = True):
    return [ParkingLot(floor, x, y, available) for x, y in coords]


# ── euclidean_distance ────────────────────────────────────────────────────────

def test_euclidean_distance_exact():
    engine = _make_engine()
    gate = engine.gate_controller.find_gate_by_id("A")  # (2, 5)
    lot = ParkingLot(1, 2, 5)                            # same position → 0
    assert engine.euclidean_distance(lot, gate) == 0.0


def test_euclidean_distance_known_value():
    engine = _make_engine()
    gate = engine.gate_controller.find_gate_by_id("A")  # (2, 5)
    lot = ParkingLot(1, 5, 9)                            # Δx=3, Δy=4 → 5
    assert engine.euclidean_distance(lot, gate) == 5.0


# ── find_closest_parking_lot ──────────────────────────────────────────────────

def test_returns_closest_lot_on_correct_floor():
    """Closest available lot on the requested floor is selected."""
    engine = _make_engine()
    near = ParkingLot(1, 2, 5)   # exactly at Gate A (2,5) → distance 0
    mid  = ParkingLot(1, 2, 4)   # distance 1
    far  = ParkingLot(1, 2, 2)   # distance 3
    engine.parking_controller.parking_lots = [far, mid, near]

    result = engine.find_closest_parking_lot("Korean Air", 1)

    assert result is near


def test_ignores_lots_on_other_floors():
    """Lots on a different floor are not considered even if closer."""
    engine = _make_engine()
    wrong_floor = ParkingLot(2, 2, 5)   # floor 2, distance 0 to Gate A
    right_floor = ParkingLot(1, 0, 0)   # floor 1, farther
    engine.parking_controller.parking_lots = [wrong_floor, right_floor]

    result = engine.find_closest_parking_lot("Korean Air", 1)

    assert result is right_floor


def test_ignores_occupied_lots():
    """Occupied lots are skipped even if they are the closest."""
    engine = _make_engine()
    occupied = ParkingLot(1, 2, 5, False)   # closest to Gate A but occupied
    available = ParkingLot(1, 0, 0, True)
    engine.parking_controller.parking_lots = [occupied, available]

    result = engine.find_closest_parking_lot("Korean Air", 1)

    assert result is available


def test_returns_none_for_unknown_airline():
    engine = _make_engine()
    engine.parking_controller.parking_lots = _lots(1, [(1, 1)])

    result = engine.find_closest_parking_lot("Ghost Airline", 1)

    assert result is None


def test_returns_none_for_unknown_gate():
    """Airline exists but its gate is not loaded."""
    engine = _make_engine()
    engine.airline_controller.add_airline("Mystery Air", "Z")  # gate Z not seeded
    engine.parking_controller.parking_lots = _lots(1, [(1, 1)])

    result = engine.find_closest_parking_lot("Mystery Air", 1)

    assert result is None


def test_returns_none_when_no_lots_on_floor():
    engine = _make_engine()
    engine.parking_controller.parking_lots = _lots(2, [(1, 1)])  # all on floor 2

    result = engine.find_closest_parking_lot("Korean Air", 1)

    assert result is None


def test_returns_none_when_all_lots_occupied():
    engine = _make_engine()
    engine.parking_controller.parking_lots = _lots(1, [(1, 1), (2, 2)], available=False)

    result = engine.find_closest_parking_lot("Korean Air", 1)

    assert result is None


def test_returns_none_when_no_lots_at_all():
    engine = _make_engine()
    engine.parking_controller.parking_lots = []

    result = engine.find_closest_parking_lot("Korean Air", 1)

    assert result is None


# ── gate-specific closest-lot tests ──────────────────────────────────────────

def test_gate_a_airlines_closest_to_gate_a():
    """Korean Air and United (Gate A at x=2,y=5) pick the lot nearest the right edge."""
    engine = _make_engine()
    near_a = ParkingLot(1, 2, 4)   # dist to A=1, dist to B=5  → A wins
    near_b = ParkingLot(1, 2, 0)   # dist to B=1, dist to A=5  → B wins
    engine.parking_controller.parking_lots = [near_a, near_b]

    assert engine.find_closest_parking_lot("Korean Air", 1) is near_a
    assert engine.find_closest_parking_lot("United", 1) is near_a


def test_gate_b_airlines_closest_to_gate_b():
    """Air Canada and Lufthansa (Gate B at x=2,y=-1) pick the lot nearest the left edge."""
    engine = _make_engine()
    near_a = ParkingLot(1, 2, 4)   # dist to A=1, dist to B=5  → A wins
    near_b = ParkingLot(1, 2, 0)   # dist to B=1, dist to A=5  → B wins
    engine.parking_controller.parking_lots = [near_a, near_b]

    assert engine.find_closest_parking_lot("Air Canada", 1) is near_b
    assert engine.find_closest_parking_lot("Lufthansa", 1) is near_b


def test_gate_c_airlines_closest_to_gate_c():
    """Delta and JAL (Gate C at x=-1,y=2) pick the lot nearest the top edge."""
    engine = _make_engine()
    near_c = ParkingLot(1, 0, 2)   # dist to C=1, dist to D=5  → C wins
    near_d = ParkingLot(1, 4, 2)   # dist to D=1, dist to C=5  → D wins
    engine.parking_controller.parking_lots = [near_c, near_d]

    assert engine.find_closest_parking_lot("Delta", 1) is near_c
    assert engine.find_closest_parking_lot("JAL", 1) is near_c


def test_gate_d_airlines_closest_to_gate_d():
    """Canadian North and Alaska Airlines (Gate D at x=5,y=2) pick the lot nearest the bottom edge."""
    engine = _make_engine()
    near_c = ParkingLot(1, 0, 2)   # dist to C=1, dist to D=5  → C wins
    near_d = ParkingLot(1, 4, 2)   # dist to D=1, dist to C=5  → D wins
    engine.parking_controller.parking_lots = [near_c, near_d]

    assert engine.find_closest_parking_lot("Canadian North", 1) is near_d
    assert engine.find_closest_parking_lot("Alaska Airlines", 1) is near_d


def test_different_gates_pick_different_spots():
    """Two airlines on different gates select different closest lots."""
    engine = _make_engine()
    near_a = ParkingLot(1, 2, 4)   # closest to Gate A (right edge)
    near_b = ParkingLot(1, 2, 0)   # closest to Gate B (left edge)
    engine.parking_controller.parking_lots = [near_a, near_b]

    result_a = engine.find_closest_parking_lot("Korean Air", 1)   # Gate A
    result_b = engine.find_closest_parking_lot("Air Canada", 1)   # Gate B

    assert result_a is near_a
    assert result_b is near_b
    assert result_a is not result_b


# ── assign_spot_to_destination (async, controller methods patched) ────────────
#
# motor (the MongoDB async driver) is incompatible with Python 3.11 in this
# venv, so we can't import app.db. Instead we patch the three load_*_from_db
# coroutines and update_lot_availability directly on the controller instances
# to avoid touching motor at all.

def _noop_coro(*_args, **_kwargs):
    async def _inner(*a, **k):
        pass
    return _inner()


def _make_engine_for_async(lots: list[ParkingLot]) -> ParkingSpotAssignEngine:
    """Engine whose DB calls are no-ops; in-memory state is set directly."""
    engine = _make_engine()
    engine.parking_controller.parking_lots = lots

    # Stub out all DB-touching coroutines so asyncio.run won't hit motor
    engine.airline_controller.load_airlines_from_db = _noop_coro
    engine.gate_controller.load_gates_from_db = _noop_coro
    engine.parking_controller.load_parking_lots_from_db = _noop_coro

    return engine


def test_assign_returns_closest_spot():
    """assign_spot_to_destination returns the closest available lot."""
    lot = ParkingLot(1, 2, 4)   # 1 unit from Gate A (2,5) — closest in grid
    update_calls: list = []

    async def fake_update(_db, _col, lot_id, is_available):
        update_calls.append((lot_id, is_available))

    engine = _make_engine_for_async([lot])
    engine.parking_controller.update_lot_availability = fake_update

    result = asyncio.run(
        engine.assign_spot_to_destination(
            airline_name="Korean Air",
            floor_level=1,
            db_name="parkingLotDB",
            airline_collection_name="airlines",
            gate_collection_name="gates",
            parking_collection_name="parkingLotCollection",
        )
    )

    assert result is lot
    assert update_calls == [(lot.id, False)]


def test_assign_returns_none_when_no_lots():
    """assign_spot_to_destination returns None when no lots exist."""
    engine = _make_engine_for_async([])

    result = asyncio.run(
        engine.assign_spot_to_destination(
            airline_name="Korean Air",
            floor_level=1,
            db_name="parkingLotDB",
            airline_collection_name="airlines",
            gate_collection_name="gates",
            parking_collection_name="parkingLotCollection",
        )
    )

    assert result is None


def test_assign_picks_closest_and_calls_update():
    """assign_spot_to_destination selects the closest lot and calls update with False."""
    near = ParkingLot(1, 2, 4)   # 1 unit from Gate A (2,5)
    far  = ParkingLot(1, 0, 0)   # far from Gate A
    update_calls: list = []

    async def fake_update(_db, _col, lot_id, is_available):
        update_calls.append((lot_id, is_available))

    engine = _make_engine_for_async([far, near])
    engine.parking_controller.update_lot_availability = fake_update

    result = asyncio.run(
        engine.assign_spot_to_destination(
            airline_name="Korean Air",
            floor_level=1,
            db_name="parkingLotDB",
            airline_collection_name="airlines",
            gate_collection_name="gates",
            parking_collection_name="parkingLotCollection",
        )
    )

    assert result is near
    assert update_calls == [(near.id, False)]
