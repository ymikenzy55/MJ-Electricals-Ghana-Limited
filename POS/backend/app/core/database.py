import logging
from typing import AsyncGenerator
from sqlalchemy import create_engine, event, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

logger = logging.getLogger("mj_pos")

# "local" mode: the app database is the on-device SQLite file and the cloud
# DATABASE_URL is used only by the sync engine. "cloud" mode keeps the
# original behaviour — the app talks directly to the cloud database.
IS_LOCAL = settings.POS_MODE == "local"
ACTIVE_DATABASE_URL = settings.LOCAL_DATABASE_URL if IS_LOCAL else settings.DATABASE_URL


def _build_engine(url: str):
    """Create a synchronous engine suited to the dialect.

    SQLite (local/offline mode) needs ``check_same_thread=False`` and no pool
    tuning; Postgres gets a pooled, pre-pinged engine.
    """
    if url.startswith("sqlite"):
        sqlite_engine = create_engine(
            url,
            connect_args={"check_same_thread": False, "timeout": 30},
            pool_pre_ping=True,
        )

        @event.listens_for(sqlite_engine, "connect")
        def _sqlite_pragmas(dbapi_conn, _):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA busy_timeout=30000")
            cursor.close()

        return sqlite_engine
    
    # For PostgreSQL, use psycopg (version 3) driver
    # Ensure URL uses postgresql+psycopg:// format
    sync_url = url
    if url.startswith("postgresql+asyncpg://"):
        sync_url = url.replace("postgresql+asyncpg://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        sync_url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    
    return create_engine(
        sync_url,
        pool_size=10,
        max_overflow=20,
        pool_recycle=300,
        pool_pre_ping=True,
    )


def _build_async_engine(url: str):
    """Create an async engine for PostgreSQL connections.
    
    SQLite doesn't support async in SQLAlchemy, so we return None for it.
    """
    if url.startswith("sqlite"):
        return None
    
    # Ensure we're using asyncpg
    if not url.startswith("postgresql+asyncpg://"):
        if url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        else:
            logger.error(f"❌ Invalid DATABASE_URL format: {url}")
            raise ValueError("DATABASE_URL must start with postgresql:// or postgresql+asyncpg://")
    
    # Ensure SSL parameter for asyncpg (ssl=require for SQLAlchemy compatibility)
    # Note: When using asyncpg through SQLAlchemy, use 'ssl=' not 'sslmode='
    if "ssl=" not in url and "sslmode=" not in url:
        url += "?ssl=require" if "?" not in url else "&ssl=require"
    elif "sslmode=" in url:
        # Replace sslmode= with ssl= for asyncpg through SQLAlchemy
        url = url.replace("?sslmode=", "?ssl=").replace("&sslmode=", "&ssl=")
    
    print(f"🔍 POS backend: Creating async engine with URL: {url}")
    
    return create_async_engine(
        url,
        pool_size=10,
        max_overflow=20,
        pool_recycle=300,
        pool_pre_ping=True,
        echo=settings.ENVIRONMENT == "development",
    )


engine = _build_engine(ACTIVE_DATABASE_URL)
async_engine = _build_async_engine(ACTIVE_DATABASE_URL)
IS_SQLITE = engine.dialect.name == "sqlite"
IS_ASYNC_AVAILABLE = async_engine is not None

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

if IS_ASYNC_AVAILABLE:
    AsyncSessionLocal = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )
else:
    AsyncSessionLocal = None


class Base(DeclarativeBase):
    pass


def get_db():
    """Synchronous database session dependency (for compatibility)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """Async database session dependency (preferred for new code)."""
    if not IS_ASYNC_AVAILABLE:
        raise RuntimeError("Async database sessions are only available for PostgreSQL")
    
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def test_connection() -> bool:
    """Test database connection and return True if successful."""
    try:
        if IS_SQLITE:
            # Test SQLite connection
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("✅ POS backend: SQLite database connection successful (Local mode)")
        else:
            # Test async PostgreSQL connection
            async with async_engine.connect() as conn:
                result = await conn.execute(text("SELECT 1"))
                result.scalar()
            logger.info("✅ POS backend: PostgreSQL database connection successful")
        return True
    except Exception as e:
        logger.error(f"❌ POS backend: Database connection failed - {e}")
        return False


def for_update(query):
    """Apply a row lock where the dialect supports it.

    SQLite serializes writes on its own and rejects ``FOR UPDATE`` syntax, so
    the clause is only attached on Postgres.
    """
    if IS_SQLITE:
        return query
    return query.with_for_update()
