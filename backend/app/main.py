import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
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

@app.get("/db-test")
async def db_test():
    db = get_db()
    cols = await db.list_collection_names()
    return {"connected": True, "collections": cols}
