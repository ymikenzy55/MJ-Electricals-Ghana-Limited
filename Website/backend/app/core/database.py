"""Database engine and session factory.

Shares the same PostgreSQL database as the POS. The website reads the POS
product/variant tables directly (read-only) and writes orders to its own
website_orders table.

Note: Website backend uses synchronous sessions for now since most endpoints
are read-only catalog queries. Can be migrated to async later if needed.
"""
import logging
from typing import AsyncGenerator, Generator
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

logger = logging.getLogger("mj_website")

# Get database URL and prepare both sync and async versions
database_url = settings.DATABASE_URL
print(f"🔍 Website backend: Raw DATABASE_URL from settings: {database_url}")

# Sync URL for psycopg (needs sslmode, not ssl)
sync_url = database_url
if not sync_url.startswith("postgresql://") and not sync_url.startswith("postgresql+psycopg://"):
    if sync_url.startswith("postgresql+asyncpg://"):
        sync_url = sync_url.replace("postgresql+asyncpg://", "postgresql://", 1)
    else:
        logger.error(f"❌ Invalid DATABASE_URL format: {database_url}")
        raise ValueError("DATABASE_URL must start with postgresql:// or postgresql+asyncpg://")

# Add sslmode for psycopg if not present
if "sslmode=" not in sync_url and "ssl=" not in sync_url:
    sync_url += "?sslmode=require" if "?" not in sync_url else "&sslmode=require"
elif "ssl=" in sync_url:
    # Replace ssl= with sslmode= for psycopg
    sync_url = sync_url.replace("?ssl=", "?sslmode=").replace("&ssl=", "&sslmode=")

# Async URL for asyncpg (needs ssl=, not sslmode=, when used through SQLAlchemy)
async_url = database_url
if not async_url.startswith("postgresql+asyncpg://"):
    if async_url.startswith("postgresql://"):
        async_url = async_url.replace("postgresql://", "postgresql+asyncpg://", 1)

# Add ssl= for asyncpg if not present
if "ssl=" not in async_url and "sslmode=" not in async_url:
    async_url += "?ssl=require" if "?" not in async_url else "&ssl=require"
elif "sslmode=" in async_url:
    # Replace sslmode= with ssl= for asyncpg through SQLAlchemy
    async_url = async_url.replace("?sslmode=", "?ssl=").replace("&sslmode=", "&ssl=")

print(f"🔍 Website backend: Sync connection string: {sync_url}")
print(f"🔍 Website backend: Async connection string: {async_url}")

# Synchronous engine (for catalog endpoints)
engine = create_engine(
    sync_url,
    pool_size=10,
    max_overflow=20,
    pool_recycle=300,
    pool_pre_ping=True,
    echo=settings.ENVIRONMENT == "development",
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)

# Async engine (for future async endpoints and lifespan)
async_engine = create_async_engine(
    async_url,
    pool_size=10,
    max_overflow=20,
    pool_recycle=300,
    pool_pre_ping=True,
    echo=settings.ENVIRONMENT == "development",
)

AsyncSessionLocal = async_sessionmaker(
    async_engine, 
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

# Async engine (for future async endpoints and lifespan)
async_engine = create_async_engine(
    async_url,
    pool_size=10,
    max_overflow=20,
    pool_recycle=300,
    pool_pre_ping=True,
    echo=settings.ENVIRONMENT == "development",
)

# Async engine (for future async endpoints)
async_engine = create_async_engine(
    async_url,
    pool_size=10,
    max_overflow=20,
    pool_recycle=300,
    pool_pre_ping=True,
    echo=settings.ENVIRONMENT == "development",
)

AsyncSessionLocal = async_sessionmaker(
    async_engine, 
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    """Synchronous database session dependency (used by catalog endpoints)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """Async database session dependency (for future async endpoints)."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def test_connection() -> bool:
    """Test database connection and return True if successful."""
    try:
        # Test sync connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("✅ Website backend: Database connection successful (sync)")
        return True
    except Exception as e:
        logger.error(f"❌ Website backend: Database connection failed - {e}")
        return False
