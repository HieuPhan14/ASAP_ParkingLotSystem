from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR / "class"))

from air_line import Airline


class AirlineController:
    DEFAULT_AIRLINES = (
        ("Korean Air", "A"),
        ("United", "A"),
        ("Air Canada", "B"),
        ("Lufthansa", "B"),
        ("Delta", "C"),
        ("JAL", "C"),
        ("Canadian North", "D"),
        ("Alaska Airlines", "D"),
    )

    def __init__(self):
        self.airlines = []

    def _get_collection(self, db_name: str, collection_name: str):
        from app.db import get_db
        return get_db()[db_name][collection_name]

    def add_airline(self, name: str, gate_id: str):
        airline = Airline(name, gate_id)
        self.airlines.append(airline)

    def get_loaded_airlines(self):
        return self.airlines

    def find_airline_by_name(self, name: str):
        for airline in self.airlines:
            if airline.name == name:
                return airline
        return None

    @staticmethod
    def airline_to_doc(airline: Airline):
        return {
            "name": airline.name,
            "gate_id": airline.gate_id,
        }

    async def generate_airlines(
        self,
        db_name: str = "parkingLotDB",
        collection_name: str = "airlines",
        replace_existing: bool = True,
    ):
        from app.db import serialize_doc
        self.airlines = []
        for name, gate_id in self.DEFAULT_AIRLINES:
            self.add_airline(name, gate_id)

        docs_to_add = [self.airline_to_doc(airline) for airline in self.airlines]
        col = self._get_collection(db_name, collection_name)

        deleted_count = 0
        if replace_existing:
            delete_result = await col.delete_many({})
            deleted_count = delete_result.deleted_count

        if not docs_to_add:
            return {"inserted_count": 0, "deleted_count": deleted_count, "airlines": []}

        airlines_response = [serialize_doc(doc) for doc in docs_to_add]
        insert_result = await col.insert_many(docs_to_add)
        return {
            "inserted_count": len(insert_result.inserted_ids),
            "deleted_count": deleted_count,
            "airlines": airlines_response,
        }

    async def load_airlines_from_db(self, db_name: str, collection_name: str):
        col = self._get_collection(db_name, collection_name)
        docs = await col.find({}).to_list(length=None)
        self.airlines = []
        for doc in docs:
            self.add_airline(doc["name"], doc["gate_id"])

    async def get_all_airlines(
        self,
        db_name: str,
        collection_name: str,
        limit: int = 1000,
    ):
        from app.db import serialize_doc
        col = self._get_collection(db_name, collection_name)
        docs = await col.find({}).limit(limit).to_list(length=limit)
        return [serialize_doc(doc) for doc in docs]

    async def delete_all_airlines(self, db_name: str, collection_name: str):
        col = self._get_collection(db_name, collection_name)
        result = await col.delete_many({})
        return {"deleted_count": result.deleted_count}


if __name__ == "__main__":
    controller = AirlineController()
    controller.add_airline("Korean Air", "A")
    controller.add_airline("Air Canada", "B")
    for airline in controller.get_loaded_airlines():
        print(f"Airline: {airline.name}, Gate: {airline.gate_id}")
