from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from parking_lot import ParkingLot


class ParkingController:
    def __init__(self):
        self.parking_lots = []

    def generate_parking_lots(self, row: int, column: int):
        # Generate parking lots in a 2d grid
        for x in range(row):
            for y in range(column):
                lot = ParkingLot(2, x, y, "A", True)
                self.parking_lots.append(lot)

    def get_available_lots(self):
        # Return only available parking lots
        return [lot for lot in self.parking_lots if lot.is_available]
    
    def display_lots(self):
        # showing all parking lots with their status
        for lot in self.parking_lots:
            status = "Available" if lot.is_available else "Occupied"
            print(f"parking lot id: {lot.id},floor level: {lot.parking_floor_level}, Location: {lot.location}, Status: {status}, Zone: {lot.zone}")
    
    def update_a_spot_occupied(self, x: float, y: float, occupied: bool):
        # Update a specific parking lot's availability
        for lot in self.parking_lots:
            if lot.location == (x, y):
                lot.is_available = occupied
                return

        print("Parking lot not found.")
        return
                
    
    def display_occupied_lots(self):
        # showing only occupied parking lots
        for lot in self.parking_lots:
            if lot.is_available == False:
                print("Occupied Lot:", lot.location)
                
    
    def get_parking_lot_by_zone(self, zone: str):
        # Return parking lots in a specific zone
        return [lot for lot in self.parking_lots if lot.zone == zone]
    
    def get_current_parking_lots(self):
        return self.parking_lots
    
    
    @staticmethod
    def lot_to_doc(lot: ParkingLot):
        return {
            "lot_id": lot.id,
            "parking_floor_level": lot.parking_floor_level,
            "location": {
                "x": lot.location[0],
                "y": lot.location[1],
            },
            "zone": lot.zone,
            "is_available": lot.is_available,
        }

    async def save_parking_lots_to_mongodb(
        self,
        db_name: str = "parkingLotDB",
        collection_name: str = "parkingLotCollection",
    ):
        from app.db import get_db

        db = get_db()
        target_collection = db.client[db_name][collection_name]
        docs_to_add = [self.lot_to_doc(lot) for lot in self.get_current_parking_lots()]
        if not docs_to_add:
            return {"inserted_count": 0}
        result = await target_collection.insert_many(docs_to_add)
        return {"inserted_count": len(result.inserted_ids)}
            
    
    

if __name__ == "__main__":
    controller = ParkingController()
    controller.generate_parking_lots(3, 3)
    available_lots = controller.get_available_lots()
    print(f"Total Available Lots: {len(available_lots)}")
    # controller.display_lots()
    controller.update_a_spot_occupied(1, 1, False)
    controller.update_a_spot_occupied(1, 2, False)
    controller.display_lots()
    controller.display_occupied_lots()
    print("After updating 2 lots to occupied:")
    print(f"Total Available Lots: {len(controller.get_available_lots())}")
 
