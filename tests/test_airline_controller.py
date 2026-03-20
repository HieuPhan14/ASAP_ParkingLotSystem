import asyncio
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR / "controller"))
sys.path.insert(0, str(BACKEND_DIR / "class"))

from airline_controller import AirlineController
import app.db as db_module


class _FakeDeleteResult:
    def __init__(self, deleted_count: int):
        self.deleted_count = deleted_count


class _FakeInsertResult:
    def __init__(self, inserted_count: int):
        self.inserted_ids = list(range(inserted_count))


class _FakeCollection:
    def __init__(self):
        self.docs = [{"name": "existing"}]

    async def delete_many(self, _query: dict):
        deleted_count = len(self.docs)
        self.docs = []
        return _FakeDeleteResult(deleted_count)

    async def insert_many(self, docs):
        self.docs.extend(docs)
        return _FakeInsertResult(len(docs))


class _FakeDatabase:
    def __init__(self, collection: _FakeCollection):
        self._collection = collection

    def __getitem__(self, _collection_name: str):
        return self._collection


class _FakeClient:
    def __init__(self, collection: _FakeCollection):
        self._collection = collection

    def __getitem__(self, _db_name: str):
        return _FakeDatabase(self._collection)


class _FakeDB:
    def __init__(self, collection: _FakeCollection):
        self.client = _FakeClient(collection)


def test_generate_airlines_replaces_existing_docs(monkeypatch):
    collection = _FakeCollection()
    monkeypatch.setattr(db_module, "get_db", lambda: _FakeDB(collection))

    controller = AirlineController()
    result = asyncio.run(
        controller.generate_airlines(
            db_name="parkingLotDB",
            collection_name="airlines",
            replace_existing=True,
        )
    )

    assert result["deleted_count"] == 1
    assert result["inserted_count"] == len(controller.DEFAULT_AIRLINES)
    assert len(collection.docs) == len(controller.DEFAULT_AIRLINES)
    assert {doc["name"] for doc in collection.docs} == {
        airline[0] for airline in controller.DEFAULT_AIRLINES
    }


def test_generate_airlines_can_append_without_replacing(monkeypatch):
    collection = _FakeCollection()
    monkeypatch.setattr(db_module, "get_db", lambda: _FakeDB(collection))

    controller = AirlineController()
    result = asyncio.run(
        controller.generate_airlines(
            db_name="parkingLotDB",
            collection_name="airlines",
            replace_existing=False,
        )
    )

    assert result["deleted_count"] == 0
    assert result["inserted_count"] == len(controller.DEFAULT_AIRLINES)
    assert len(collection.docs) == 1 + len(controller.DEFAULT_AIRLINES)
