# app/db.py
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "assessment_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "employees")

client = AsyncIOMotorClient(MONGO_URI)
db = client[DB_NAME]
employees_col = db[COLLECTION_NAME]

async def ensure_indexes_and_validator():
    # create unique index on employee_id
    try:
        await employees_col.create_index("employee_id", unique=True)
    except Exception:
        # ignore if index creation fails due to race or permission
        pass

    # JSON Schema validator (best-effort)
    validator = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["employee_id", "name", "department", "salary", "joining_date", "skills"],
            "properties": {
                "employee_id": {"bsonType": "string"},
                "name": {"bsonType": "string"},
                "department": {"bsonType": "string"},
                "salary": {"bsonType": ["int", "double"]},
                "joining_date": {"bsonType": "string"},
                "skills": {"bsonType": "array", "items": {"bsonType": "string"}},
            },
        }
    }

    try:
        collist = await db.list_collection_names()
        if COLLECTION_NAME in collist:
            await db.command({
                "collMod": COLLECTION_NAME,
                "validator": validator,
                "validationLevel": "moderate"
            })
        else:
            await db.create_collection(COLLECTION_NAME, validator=validator)
    except Exception:
        # some Mongo setups may not allow collMod - skip silently
        pass
