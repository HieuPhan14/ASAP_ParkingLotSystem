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
from controller.destination_controller import DestinationController
from parking_spot_assign_engine import ParkingSpotAssignEngine
from .db import get_db

load_dotenv()
DB_NAME = os.getenv("DB_NAME")
COLLECTION_NAME = os.getenv("COLLECTION_NAME")

app = FastAPI(title="Smart Parking API")

# FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
# origins = 

origins = ["http://localhost:5174/", "http://localhost:5173/"]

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




# @app.api_route("/parking-lots/seed", methods=["GET", "POST"])
# async def seed_parking_lots(row: int = 3, column: int = 3):
#     controller = ParkingController()
#     controller.generate_parking_lots(row, column)
#     result = await controller.save_parking_lots_to_mongodb()
#     return {
#         "generated_count": len(controller.parking_lots),
#         "inserted_count": result["inserted_count"],
#         "collection": "parking_lots",
#     }


# @app.get("/parking-lots")
# async def get_all_parking_lots(limit: int = 1000):
#     if limit < 1:
#         raise HTTPException(status_code=400, detail="limit must be >= 1")

#     try:
#         db = get_db()
#         parking_db = db.client["parking_db"]
#         collections = await parking_db.list_collection_names()
#         payload = {}
#         for name in collections:
#             docs = await parking_db[name].find({}).limit(limit).to_list(length=limit)
#             payload[name] = [_serialize_doc(doc) for doc in docs]

#         return {
#             "database": "sample_analytics",
#             "collections": collections,
#             "limit_per_collection": limit,
#             "data": payload,
#         }
#     except Exception as exc:
#         raise HTTPException(status_code=500, detail=f"Failed to fetch sample_analytics: {exc}")
        
      
    
    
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


@app.get("/sample-analytics")
async def get_sample_analytics_data(limit_per_collection: int = 100):
    if limit_per_collection < 1:
        raise HTTPException(status_code=400, detail="limit_per_collection must be >= 1")

    try:
        db = get_db()
        target_db = db.client["sample_analytics"]
        collections = await target_db.list_collection_names()

        payload = {}
        for name in collections:
            docs = await target_db[name].find({}).limit(limit_per_collection).to_list(length=limit_per_collection)
            payload[name] = [_serialize_doc(doc) for doc in docs]

        return {
            "database": "sample_analytics",
            "collections": collections,
            "limit_per_collection": limit_per_collection,
            "data": payload,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch sample_analytics: {exc}")


@app.get("/sample-analytics/{collection_name}")
async def get_sample_analytics_collection(collection_name: str, limit: int = 200):
    if limit < 1:
        raise HTTPException(status_code=400, detail="limit must be >= 1")

    try:
        db = get_db()
        target_db = db.client["sample_analytics"]
        docs = await target_db[collection_name].find({}).limit(limit).to_list(length=limit)
        return {
            "database": "sample_analytics",
            "collection": collection_name,
            "count": len(docs),
            "data": [_serialize_doc(doc) for doc in docs],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch sample_analytics.{collection_name}: {exc}")



# @app.post("/seed_parking_lots")
# async def seed_parking_lots(row: int, column:int):
#     parking_controller = ParkingController()
#     parking_controller.generate_parking_lots(row, column)
#     parking_controller.update_a_spot_occupied(0, 1, False)
#     parking_controller.update_a_spot_occupied(2, 0, False)
#     result = await parking_controller.save_parking_lots_to_mongodb()
#     return {result.inserted_id}
    
    
    
    
# @app.post("/seed_parking_lots")
# async def seed_parking_lots(
#     row: int,
#     column: int,
#     db_name: str = "test_pakring",
#     collection_name: str = "parking",
# ):
#     parking_controller = ParkingController()
#     parking_controller.generate_parking_lots(row, column)
#     result = await parking_controller.save_parking_lots_to_mongodb(
#         db_name=db_name,
#         collection_name=collection_name,
#     )
#     return {
#         "generated_count": len(parking_controller.parking_lots),
#         "inserted_count": result["inserted_count"],
#         "database": db_name,
#         "collection": collection_name,
#     }
    

# @app.get("/get_all_parking_spots")
# async def get_all_parking_spots(
#     limit: int = 1000,
#     db_name: str = "test_pakring",
#     collection_name: str = "parking",
# ):
#     if limit < 1:
#         raise HTTPException(status_code=400, detail="limit must be >= 1")

#     try:
#         db = get_db()
#         target_collection = db.client[db_name][collection_name]
#         docs = await target_collection.find({}).limit(limit).to_list(length=limit)
#         return {
#             "database": db_name,
#             "collection": collection_name,
#             "count": len(docs),
#             "data": [_serialize_doc(doc) for doc in docs],
#         }
#     except Exception as exc:
#         raise HTTPException(status_code=500, detail=f"Failed to fetch {db_name}.{collection_name}: {exc}")


# @app.get("/get_all_parking_lots")
# async def get_all_parking_lots(
#     limit: int = 1000,
#     db_name: str = "test_pakring",
#     collection_name: str = "parking",
# ):
#     return await get_all_parking_spots(
#         limit=limit,
#         db_name=db_name,
#         collection_name=collection_name,
#     )



@app.post("/seed_parking_lots_db")
async def seed_parking_lots_db(
    row: int,
    column: int,
    db_name: str = "parkingLotDB",
    collection_name: str = "parking_lots",
):
    parking_controller = ParkingController()
    parking_controller.generate_parking_lots(row, column)
    result = await parking_controller.save_parking_lots_to_mongodb(
        db_name=db_name,
        collection_name=collection_name,
    )
    return {
        "generated_count": len(parking_controller.parking_lots),
        "inserted_count": result["inserted_count"],
        "database": db_name,
        "collection": collection_name,
    }
    
    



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
        # print(
        #     f"Updated lot_id={lot_id} occupancy to is_available={is_available} in {db_name}.{collection_name}"
        # )
        # return {
        #     "success": True,
        #     "database": db_name,
        #     "collection": collection_name,
        #     "lot_id": lot_id,
        #     "is_available": is_available,
        #     "is_available": (not is_available),
        #     "data": _serialize_doc(updated_doc) if updated_doc else None,
        # }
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

    parking_controller = ParkingController()
    destination_controller = DestinationController()

    print(f"Received request to assign parking spot for floor_level={floor_level}, airline={airline}")
    # parking_lot_assign_engine will be assigning the closest parking spot to the destination

    # now it simply update the 1,1  parking spot to be occuppied
    # parking_controller.update_a_spot_occupied(1, 1, False)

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



    # engine = ParkingSpotAssignEngine()
    # assigned_spot = engine.assign_spot_to_destination(destination_name, flight_type)
    # if assigned_spot is None:
    #     raise HTTPException(status_code=404, detail="No available parking spot found for the destination.")
    # return {
    #     "assigned_spot": {
    #         "id": assigned_spot.id,
    #         "location": assigned_spot.location,
    #         "zone": assigned_spot.zone,
    #     },
    #     "destination": destination_name,
    #     "flight_type": flight_type,
    # }
