from pymongo.errors import ConnectionFailure
from motor.motor_asyncio import AsyncIOMotorGridFSBucket, AsyncIOMotorClient
from dotenv import load_dotenv
import logging
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

db = None
client = None
fs = None
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__.upper())


async def connect_to_mongo():
    """Establish the asynchronous MongoDB connection."""
    global client, db, fs
    try:
        client = AsyncIOMotorClient(MONGO_URI)
        db = client["financial_db"]
        fs = AsyncIOMotorGridFSBucket(db)

        logger.info("MongoDB connection client created successfully.")

        await client.admin.command('ping')    # Confirm connection
        logger.info("Pinged MongoDB deployment. Connection successful!")
    except ConnectionFailure:
        logger.exception("Failed to connect to MongoDB.")
    except Exception as e:
        logger.exception(f"An error occurred during database connection: {e}")

async def close_mongo_connection():
    """Close the asynchronous MongoDB connection."""
    global client
    if client:
        client.close()
        logger.info("MongoDB connection closed.")

async def get_db():
    """Get the database, ensuring the client exists."""
    global db
    if db is None:
        await connect_to_mongo()
        logger.warning("Database not initialized. Staring `connect_to_mongo`")
    
    if db is None:
        raise Exception("There is some issue with connection.")
    return db

async def get_users_collection():
    """Get the users collection, ensuring the client exists."""
    global db
    if db is None:
        await connect_to_mongo()
        logger.warning("Database not initialized. Staring `connect_to_mongo`")
    
    if db is None:
        raise Exception("There is some issue with connection.")
    return db["users"]

async def get_fs_bucket():
    """Get the GridFS bucket."""
    global fs
    if fs is None:
        await connect_to_mongo()
        logger.warning("GridFS bucket not initialized. Check server startup.")
    return fs

