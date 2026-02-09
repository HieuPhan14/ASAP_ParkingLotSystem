import os
from pathlib import Path
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from bson import ObjectId

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from controller.parking_controller import ParkingController
from controller.destination_controller import DestinationController
from .db import get_db

load_dotenv()

app = FastAPI(title="Smart Parking API")

FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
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


@app.get("/parking-lots")
async def get_all_parking_lots(limit: int = 1000):
    if limit < 1:
        raise HTTPException(status_code=400, detail="limit must be >= 1")

    try:
        db = get_db()
        cursor = db.parking_lots.find({}).limit(limit)
        docs = await cursor.to_list(length=limit)

        for doc in docs:
            if "_id" in doc and isinstance(doc["_id"], ObjectId):
                doc["_id"] = str(doc["_id"])

        return {"count": len(docs), "data": docs}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch parking_lots: {exc}")
    
    

@app.post("/seed_parking_lots")
async def seed_parking_lots(row: int, column:int):
    parking_controller = ParkingController()
    parking_controller.generate_parking_lots(row, column)
    parking_controller.update_a_spot_occupied(0, 1, False)
    parking_controller.update_a_spot_occupied(2, 0, False)
    result = await parking_controller.save_parking_lots_to_mongodb()
    return {result.inserted_id
    
    
    
    
