from pathlib import Path
import sys
from bson import ObjectId

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR / "class"))

from air_line import Airline


def _serialize_doc(doc: dict) -> dict:
    return {k: str(v) if isinstance(v, ObjectId) else v for k, v in doc.items()}
class AirlineController:
    DEFAULT_AIRLINES = (
        ("Korean Air", 0, 1, "A"),
        ("United", 0, 4, "A"),
        ("Air Canada", 0, 10, "B"),
        ("Lufthansa", 0, 13, "B"),
        ("Delta", 0, 7, "C"),
        ("JAL", 0, 16, "C"),
        ("Korean", 0, 19, "A"),
        ("korean", 0, 22, "A"),
    )

    def __init__(self):
        # airlines will be retrieved from the database in a real implementation, but for now we will just hardcode some airlines
        # right now, list is fine, but later on when parking lot size exceeds 100
        # think about other data structure to store airlines for faster retrieval
        self.airlines = []

    def add_airline(self, name:str, x:float, y:float, zone:str):
        airline = Airline(name, x, y, zone)
        self.airlines.append(airline)

    def get_loaded_airlines(self):
        return self.airlines

    def find_airline_by_name(self, name:str):
        for airline in self.airlines:
            if airline.name == name:
                return airline
        return "Not Found"
    
    def get_zone_by_airline_name(self, name:str):
        airline = self.find_airline_by_name(name)
        if airline != "Not Found":
            return airline.zone
        return "Not Found"

    @staticmethod
    def airline_to_doc(airline: Airline):
        return {
            "name": airline.name,
            "x": airline.x,
            "y": airline.y,
            "zone": airline.zone,
        }

    async def generate_airlines(
        self,
        db_name: str = "parkingLotDB",
        collection_name: str = "airlines",
        replace_existing: bool = True,
    ):
        from app.db import get_db

        self.airlines = []
        for name, x, y, zone in self.DEFAULT_AIRLINES:
            self.add_airline(name, x, y, zone)

        docs_to_add = [self.airline_to_doc(airline) for airline in self.airlines]
        db = get_db()
        target_collection = db.client[db_name][collection_name]

        deleted_count = 0
        if replace_existing:
            delete_result = await target_collection.delete_many({})
            deleted_count = delete_result.deleted_count

        if not docs_to_add:
            return {"inserted_count": 0, "deleted_count": deleted_count, "airlines": []}

        # Capture the serializable docs before insert_many mutates them with _id
        airlines_response = [dict(doc) for doc in docs_to_add]
        insert_result = await target_collection.insert_many(docs_to_add)
        return {
            "inserted_count": len(insert_result.inserted_ids),
            "deleted_count": deleted_count,
            "airlines": airlines_response,
        }

    async def load_airlines_from_db(self, db_name: str, collection_name: str):
        from app.db import get_db

        db = get_db()
        target_collection = db.client[db_name][collection_name]
        docs = await target_collection.find({}).to_list(length=None)
        self.airlines = []
        for doc in docs:
            self.add_airline(doc["name"], doc["x"], doc["y"], doc["zone"])

    async def get_all_airlines(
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
    
    
    


if __name__ == "__main__":
    controller = AirlineController()
    controller.add_airline("Korean Air", 0, 1, "A")
    controller.add_airline("Air Canada", 0, 10, "B")
    all_airlines = controller.get_loaded_airlines()
    for airline in all_airlines:
        print(f"Airline: {airline.name}, Coordinates: ({airline.x}, {airline.y}), Zone: {airline.zone}")
