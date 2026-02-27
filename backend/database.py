import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/policy_engine")
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")

# Handle asyncpg ssl mode mapping
if "sslmode=require" in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("?sslmode=require", "")
    engine = create_async_engine(DATABASE_URL, echo=False, connect_args={
        "ssl": "require",
        "statement_cache_size": 0,
        "prepared_statement_cache_size": 0
    })
else:
    engine = create_async_engine(DATABASE_URL, echo=False, connect_args={
        "statement_cache_size": 0,
        "prepared_statement_cache_size": 0
    })
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

async def get_db():
    async with async_session() as session:
        yield session

# MongoDB setup
mongo_client = AsyncIOMotorClient(MONGO_URL)
mongo_db = mongo_client["policy_engine"]

def get_mongo_db():
    return mongo_db
