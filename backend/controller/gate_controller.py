from pathlib import Path
import sys
from bson import ObjectId

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR / "class"))

from gate import Gate


def _serialize_doc(doc: dict) -> dict:
    return {k: str(v) if isinstance(v, ObjectId) else v for k, v in doc.items()}


class GateController:
    DEFAULT_GATES = (
        ("A", 1, 2, 5),
        ("B", 1, 2, -1),
        ("C", 1, -1, 2),
        ("D", 1, 5, 2)
    )

    def __init__(self):
        self.gates = []

    def add_gate(self, gate_id: str, level: int, x: float, y: float):
        gate = Gate(gate_id, level, x, y)
        self.gates.append(gate)

    def get_loaded_gates(self):
        return self.gates

    def find_gate_by_id(self, gate_id: str):
        for gate in self.gates:
            if gate.gate_id == gate_id:
                return gate
        return None

    @staticmethod
    def gate_to_doc(gate: Gate):
        return {
            "gate_id": gate.gate_id,
            "level": gate.level,
            "location": {
                "x": gate.x,
                "y": gate.y,
            },
        }

    async def generate_gates(
        self,
        db_name: str = "parkingLotDB",
        collection_name: str = "gates",
        replace_existing: bool = True,
    ):
        from app.db import get_db

        self.gates = []
        for gate_id, level, x, y in self.DEFAULT_GATES:
            self.add_gate(gate_id, level, x, y)

        docs_to_add = [self.gate_to_doc(gate) for gate in self.gates]
        db = get_db()
        target_collection = db.client[db_name][collection_name]

        deleted_count = 0
        if replace_existing:
            delete_result = await target_collection.delete_many({})
            deleted_count = delete_result.deleted_count

        if not docs_to_add:
            return {"inserted_count": 0, "deleted_count": deleted_count, "gates": []}

        gates_response = [dict(doc) for doc in docs_to_add]
        insert_result = await target_collection.insert_many(docs_to_add)
        return {
            "inserted_count": len(insert_result.inserted_ids),
            "deleted_count": deleted_count,
            "gates": gates_response,
        }

    async def load_gates_from_db(self, db_name: str, collection_name: str):
        from app.db import get_db

        db = get_db()
        target_collection = db.client[db_name][collection_name]
        docs = await target_collection.find({}).to_list(length=None)
        self.gates = []
        for doc in docs:
            self.add_gate(doc["gate_id"], doc["level"], doc["location"]["x"], doc["location"]["y"])

    async def get_all_gates(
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
    controller = GateController()
    controller.add_gate("A", 3, 2, 8)
    controller.add_gate("B", 3, 4, 9)
    for gate in controller.get_loaded_gates():
        print(f"Gate: {gate.gate_id}, Level: {gate.level}, Location: {gate.get_location()}")
