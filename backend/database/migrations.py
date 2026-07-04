"""
LUMI Database Migrations
Creates all tables on application startup.
"""

import asyncio
import logging
from backend.database.models import Base
from backend.database.connection import get_engine

logger = logging.getLogger("lumi.database")


async def create_tables():
    """Create all database tables if they don't exist."""
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ Database tables created/verified successfully")


async def drop_tables():
    """Drop all database tables. USE WITH CAUTION."""
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    logger.warning("⚠️ All database tables dropped")


def init_database():
    """Synchronous wrapper to initialize database."""
    asyncio.run(create_tables())


if __name__ == "__main__":
    init_database()
    print("Database initialized successfully.")
