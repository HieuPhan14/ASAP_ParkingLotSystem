from pathlib import Path
import sys
from datetime import datetime, timezone
from bson import ObjectId

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from parking_lot import ParkingLot


def _serialize_doc(doc: dict) -> dict:
    return {k: str(v) if isinstance(v, ObjectId) else v for k, v in doc.items()}


class ParkingController:
    def __init__(self):
        self.parking_lots = []

    def generate_parking_lots(self, row: int, column: int):
        # Generate parking lots in a 2d grid on floor 1
        for x in range(row):
            for y in range(column):
                lot = ParkingLot(1, x, y, True)
                self.parking_lots.append(lot)

    def generate_parking_lots_multi_floor(self, rows: int, columns: int, floors: int):
        # Generate parking lots across multiple floors
        self.parking_lots = []
        for floor in range(1, floors + 1):
            for x in range(rows):
                for y in range(columns):
                    lot = ParkingLot(floor, x, y, True)
                    self.parking_lots.append(lot)

    def get_available_lots(self):
        return [lot for lot in self.parking_lots if lot.is_available]

    def display_lots(self):
        for lot in self.parking_lots:
            status = "Available" if lot.is_available else "Occupied"
            print(f"parking lot id: {lot.id}, floor level: {lot.parking_floor_level}, Location: {lot.location}, Status: {status}")

    def update_a_spot_occupied(self, x: float, y: float, occupied: bool):
        for lot in self.parking_lots:
            if lot.location == (x, y):
                lot.is_available = occupied
                return
        print("Parking lot not found.")

    def display_occupied_lots(self):
        for lot in self.parking_lots:
            if not lot.is_available:
                print("Occupied Lot:", lot.location)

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

    async def load_parking_lots_from_db(self, db_name: str, collection_name: str):
        from app.db import get_db

        db = get_db()
        target_collection = db.client[db_name][collection_name]
        docs = await target_collection.find({}).to_list(length=None)
        self.parking_lots = []
        for doc in docs:
            lot = ParkingLot(
                doc["parking_floor_level"],
                doc["location"]["x"],
                doc["location"]["y"],
                doc["is_available"],
            )
            self.parking_lots.append(lot)

    async def get_all_parking_lots(
        self,
        db_name: str,
        collection_name: str,
        limit: int = 1000,
    ):
        from app.db import get_db

        db = get_db()
        target_collection = db.client[db_name][collection_name]
        docs = await target_collection.find({}).limit(limit).to_list(length=limit)
        return [_serialize_doc(doc) for doc in docs]

    async def update_lot_availability(
        self,
        db_name: str,
        collection_name: str,
        lot_id: int,
        is_available: bool,
    ):
        from app.db import get_db

        db = get_db()
        target_collection = db.client[db_name][collection_name]
        result = await target_collection.update_one(
            {"lot_id": lot_id},
            {"$set": {"is_available": is_available}},
        )
        if result.matched_count == 0:
            return None
        updated_doc = await target_collection.find_one({"lot_id": lot_id})
        return _serialize_doc(updated_doc) if updated_doc else None

    async def atomic_claim_lot(self, db_name: str, collection_name: str, lot_id: int, airline_name: str):
        from app.db import get_db

        db = get_db()
        target_collection = db.client[db_name][collection_name]
        result = await target_collection.find_one_and_update(
            {"lot_id": lot_id, "is_available": True},
            {"$set": {"is_available": False, "assigned_at": datetime.now(timezone.utc), "assigned_airline": airline_name}},
            return_document=True,
        )
        return result

    async def delete_all_parking_lots(
        self,
        db_name: str,
        collection_name: str,
    ):
        from app.db import get_db

        db = get_db()
        target_collection = db.client[db_name][collection_name]
        result = await target_collection.delete_many({})
        return {"deleted_count": result.deleted_count}
    
    async def update_all_parking_lots_availability(
        self,
        db_name: str,
        collection_name: str,
        is_available: bool,
    ):
        from app.db import get_db

        db = get_db()
        target_collection = db.client[db_name][collection_name]
        result = await target_collection.update_many(
            {},
            {"$set": {"is_available": is_available}},
        )
        return {"matched_count": result.matched_count, "modified_count": result.modified_count}


if __name__ == "__main__":
    controller = ParkingController()
    controller.generate_parking_lots(3, 3)
    available_lots = controller.get_available_lots()
    print(f"Total Available Lots: {len(available_lots)}")
    controller.update_a_spot_occupied(1, 1, False)
    controller.update_a_spot_occupied(1, 2, False)
    controller.display_lots()
    controller.display_occupied_lots()
    print("After updating 2 lots to occupied:")
    print(f"Total Available Lots: {len(controller.get_available_lots())}")
