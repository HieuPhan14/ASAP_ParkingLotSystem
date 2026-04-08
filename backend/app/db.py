import os
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
SERVER_SELECTION_TIMEOUT_MS = int(os.getenv("MONGODB_SERVER_SELECTION_TIMEOUT_MS", "30000"))
TLS_CA_FILE = os.getenv("MONGODB_TLS_CA_FILE", "").strip()
TLS_ALLOW_INVALID_CERTS = os.getenv("MONGODB_TLS_ALLOW_INVALID_CERTS", "false").lower() == "true"

_client = None


def get_db():
    """Return the Motor async client (singleton)."""
    global _client
    if _client is None:
        client_kwargs = {
            "serverSelectionTimeoutMS": SERVER_SELECTION_TIMEOUT_MS,
        }

        if TLS_ALLOW_INVALID_CERTS:
            client_kwargs["tlsAllowInvalidCertificates"] = True

        # Atlas/SRV connections can fail TLS handshake if system CA bundle is missing.
        if MONGODB_URI.startswith("mongodb+srv://"):
            if TLS_CA_FILE:
                client_kwargs["tlsCAFile"] = TLS_CA_FILE
            else:
                try:
                    import certifi  # type: ignore

                    client_kwargs["tlsCAFile"] = certifi.where()
                except Exception:
                    pass

        _client = AsyncIOMotorClient(MONGODB_URI, **client_kwargs)
    return _client


def serialize_doc(doc: dict) -> dict:
    """Convert ObjectId fields to strings for JSON serialisation."""
    return {k: str(v) if isinstance(v, ObjectId) else v for k, v in doc.items()}
