"""Database engine and session factory.

Shares the same PostgreSQL database as the POS. The website reads the POS
product/variant tables directly (read-only) and writes orders to its own
website_orders table.
"""
import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text

from app.core.config import settings

logger = logging.getLogger("mj_website")

# Ensure we're using asyncpg driver
database_url = settings.DATABASE_URL
if not database_url.startswith("postgresql+asyncpg://"):
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    else:
        logger.error(f"❌ Invalid DATABASE_URL format: {database_url}")
        raise ValueError("DATABASE_URL must start with postgresql:// or postgresql+asyncpg://")

engine = create_async_engine(
    database_url,
    pool_size=10,
    max_overflow=20,
    pool_recycle=300,
    pool_pre_ping=True,
    echo=settings.ENVIRONMENT == "development",
)

AsyncSessionLocal = async_sessionmaker(
    engine, 
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def test_connection() -> bool:
    """Test database connection and return True if successful."""
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            result.scalar()
        logger.info("✅ Website backend: Database connection successful")
        return True
    except Exception as e:
        logger.error(f"❌ Website backend: Database connection failed - {e}")
        return False
