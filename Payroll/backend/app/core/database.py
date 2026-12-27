"""Database engine and session factory."""
import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text

from app.core.config import settings

logger = logging.getLogger("mj_payroll")

# Ensure we're using asyncpg driver
database_url = settings.DATABASE_URL
print(f"🔍 Payroll backend: Raw DATABASE_URL from settings: {database_url}")

# Convert to asyncpg format if needed
if not database_url.startswith("postgresql+asyncpg://"):
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    else:
        logger.error(f"❌ Invalid DATABASE_URL format: {database_url}")
        raise ValueError("DATABASE_URL must start with postgresql:// or postgresql+asyncpg://")

# Ensure SSL parameter for asyncpg (ssl=require)
# Note: asyncpg accepts 'ssl=' in URL params, not 'sslmode=' when used through SQLAlchemy
if "ssl=" not in database_url and "sslmode=" not in database_url:
    database_url += "?ssl=require" if "?" not in database_url else "&ssl=require"
elif "sslmode=" in database_url:
    # Replace sslmode= with ssl= for asyncpg through SQLAlchemy
    database_url = database_url.replace("?sslmode=", "?ssl=").replace("&sslmode=", "&ssl=")

print(f"🔍 Payroll backend: Final connection string: {database_url}")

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
        logger.info("✅ Payroll backend: Database connection successful")
        return True
    except Exception as e:
        logger.error(f"❌ Payroll backend: Database connection failed - {e}")
        return False
