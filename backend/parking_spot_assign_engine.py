from controller.parking_controller import ParkingController
from controller.airline_controller import AirlineController
from controller.gate_controller import GateController


class ParkingSpotAssignEngine:
    def __init__(self):
        self.parking_controller = ParkingController()
        self.airline_controller = AirlineController()
        self.gate_controller = GateController()

    def euclidean_distance(self, lot, gate):
        # function to calculate the Euclidean distance between a parking lot and a gate
        return ((lot.location[0] - gate.x) ** 2 + (lot.location[1] - gate.y) ** 2) ** 0.5

    def find_closest_parking_lot(self, airline_name: str, floor_level: int):
        airline = self.airline_controller.find_airline_by_name(airline_name)
        if airline is None:
            print(f"Airline '{airline_name}' not found.")
            return None

        gate = self.gate_controller.find_gate_by_id(airline.gate_id)
        if gate is None:
            print(f"Gate '{airline.gate_id}' not found.")
            return None

        available_lots = [
            lot for lot in self.parking_controller.get_available_lots()
            if lot.parking_floor_level == floor_level
        ]
        if not available_lots:
            print("No available parking lots on the requested floor.")
            return None

        return min(available_lots, key=lambda lot: (self.euclidean_distance(lot, gate), lot.id))

    def find_sorted_parking_lots(self, airline_name: str, floor_level: int):
        airline = self.airline_controller.find_airline_by_name(airline_name)
        if airline is None:
            print(f"Airline '{airline_name}' not found.")
            return None

        gate = self.gate_controller.find_gate_by_id(airline.gate_id)
        if gate is None:
            print(f"Gate '{airline.gate_id}' not found.")
            return None

        available_lots = [
            lot for lot in self.parking_controller.get_available_lots()
            if lot.parking_floor_level == floor_level
        ]
        if not available_lots:
            print("No available parking lots on the requested floor.")
            return None

        return sorted(available_lots, key=lambda lot: (self.euclidean_distance(lot, gate), lot.id))

    async def _assign_with_retry(
        self,
        airline_name: str,
        floor_level: int,
        db_name: str,
        parking_collection_name: str,
    ):
        sorted_lots = self.find_sorted_parking_lots(airline_name, floor_level)
        if sorted_lots is None:
            return None

        for lot in sorted_lots:
            result = await self.parking_controller.atomic_claim_lot(
                db_name, parking_collection_name, lot.id, airline_name
            )
            if result is not None:
                print(f"Assigned lot {lot.id} to {airline_name}")
                return lot

        print("All candidate lots were taken during assignment.")
        return None

    async def assign_spot_to_destination(
        self,
        airline_name: str,
        floor_level: int,
        db_name: str,
        airline_collection_name: str,
        gate_collection_name: str,
        parking_collection_name: str,
    ):
        await self.airline_controller.load_airlines_from_db(db_name, airline_collection_name)
        await self.gate_controller.load_gates_from_db(db_name, gate_collection_name)
        await self.parking_controller.load_parking_lots_from_db(db_name, parking_collection_name)

        return await self._assign_with_retry(airline_name, floor_level, db_name, parking_collection_name)


if __name__ == "__main__":
    engine = ParkingSpotAssignEngine()

    # Seed parking lots: 5x5 grid, 2 floors
    engine.parking_controller.generate_parking_lots_multi_floor(5, 5, 2)

    # Seed all 4 gates: (gate_id, level, x, y)
    engine.gate_controller.add_gate("A", 1, 2, 8)
    engine.gate_controller.add_gate("B", 1, 0, 2)
    engine.gate_controller.add_gate("C", 1, 4, 2)
    engine.gate_controller.add_gate("D", 1, 6, 5)

    # Seed all 8 airlines with their gate assignments
    engine.airline_controller.add_airline("Korean Air", "A")
    engine.airline_controller.add_airline("United", "A")
    engine.airline_controller.add_airline("Air Canada", "B")
    engine.airline_controller.add_airline("Lufthansa", "B")
    engine.airline_controller.add_airline("Delta", "C")
    engine.airline_controller.add_airline("JAL", "C")
    engine.airline_controller.add_airline("Canadian North", "D")
    engine.airline_controller.add_airline("Alaska Airlines", "D")

    # Test one airline per gate on floor 1
    test_cases = [
        ("Korean Air", 1),
        ("Air Canada", 1),
        ("Delta", 1),
        ("Canadian North", 1),
    ]
    for airline_name, floor in test_cases:
        closest_lot = engine.find_closest_parking_lot(airline_name, floor)
        if closest_lot:
            gate_id = engine.airline_controller.get_gate_id_by_airline_name(airline_name)
            gate = engine.gate_controller.find_gate_by_id(gate_id) if gate_id else None
            gate_info = f"({gate.x},{gate.y})" if gate else "unknown"
            print(
                f"{airline_name} → Gate {gate_id} {gate_info} | "
                f"Closest lot: ID {closest_lot.id}, Location {closest_lot.location}"
            )
        else:
            print(f"No parking lot found for {airline_name} on floor {floor}.")
