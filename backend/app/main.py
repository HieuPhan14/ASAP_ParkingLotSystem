import os
from pathlib import Path
import sys
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from bson import ObjectId

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from controller.parking_controller import ParkingController
from backend.controller.airline_controller import AirlineController
from parking_spot_assign_engine import ParkingSpotAssignEngine
from .db import get_db

load_dotenv()
DB_NAME = os.getenv("DB_NAME")
COLLECTION_NAME = os.getenv("COLLECTION_NAME")

app = FastAPI(title="Smart Parking API")

# FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
# origins = 

origins = ["http://localhost:5174", "http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    # allow_origins=[FRONTEND_ORIGIN],
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "API is running"}


      
    
    
def _serialize_doc(doc: dict) -> dict:
    serialized = {}
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            serialized[key] = str(value)
        else:
            serialized[key] = value
    return serialized


class AssignParkingSpotRequest(BaseModel):
    floor_level: int
    ariline: Optional[str] = None
    airline: Optional[str] = None

 
@app.get("/get_all_parking_lots_db")
async def get_all_parking_lots_db(
    limit: int = 1000):
    if limit < 1:
        raise HTTPException(status_code=400, detail="limit must be >= 1")
    try:
        db = get_db()
        target_collection = db.client[DB_NAME][COLLECTION_NAME]
        docs = await target_collection.find({}).limit(limit).to_list(length=limit)
        serialize_docs = [_serialize_doc(doc) for doc in docs]
        return serialize_docs

    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch {DB_NAME}.{COLLECTION_NAME}: {exc}")


@app.patch("/parking_lots/{lot_id}/{is_available}/availability")
async def update_parking_lot_occupancy(
    lot_id: int,
    is_available: bool,
):
    try:
        db = get_db()
        target_collection = db.client[DB_NAME][COLLECTION_NAME]

        result = await target_collection.update_one(
            {"lot_id": lot_id},
            {"$set": {"is_available": is_available}},
        )

        if result.matched_count == 0:
            raise HTTPException(
                status_code=404,
                detail=f"Lot with lot_id={lot_id} not found in {DB_NAME}.{COLLECTION_NAME}",
            )

        updated_doc = await target_collection.find_one({"lot_id": lot_id})
        if not updated_doc:
            raise HTTPException(status_code=404, detail="Lot not found")

        updated_doc = _serialize_doc(updated_doc)
        return updated_doc  # converts ObjectId -> str
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update lot occupancy for lot_id={lot_id}: {exc}",
        )

@app.delete("/remove_all_parking_lots")
async def remove_all_parking_lots():
    try:
        db = get_db()
        result = await db.client["parkingLotDB"]["parkingLotCollection"].delete_many({})
        return {
            "success": True,
            "deleted_count": result.deleted_count,
            "database": "parkingLotDB",
            "collection": "parkingLotCollection",
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to delete documents: {exc}")

@app.post("/assign_parking_spot")
async def assign_parking_spot(payload: AssignParkingSpotRequest):
    floor_level = payload.floor_level
    airline = payload.airline or payload.ariline
    if not airline:
        raise HTTPException(
            status_code=422,
            detail="Missing airline. Provide 'ariline' (frontend) or 'airline'.",
        )

    parking_assing_engine = ParkingSpotAssignEngine()
    
    print(f"Received request to assign parking spot for floor_level={floor_level}, airline={airline}")
    
    parking_assing_engine.find_the_closest_parking_lot_to_the_destination(airline, floor_level)
    
    

    # print(f"Received request to assign parking spot for floor_level={floor_level}, airline={airline}")


    # simply return a random parking lot for now, to test the frontend integration with the API
    try:
        db = get_db()
        target_collection = db.client[DB_NAME][COLLECTION_NAME]
        assigned_parking_lot = await target_collection.aggregate([
            {"$sample": {"size": 1}}]).to_list(length=1)
        assigned_doc = (
            _serialize_doc(assigned_parking_lot[0]) if assigned_parking_lot else None
        )
        return assigned_doc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to assign parking lot: {exc}")
