"""
Database connection and pooling management.
"""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
import logging
from app.core.settings import settings
from app.core.exceptions import DatabaseConnectionException

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages MongoDB connections with pooling."""
    
    _instance: Optional["DatabaseManager"] = None
    _client: Optional[AsyncIOMotorClient] = None
    _db: Optional["AsyncIOMotorDatabase"] = None
    
    def __new__(cls) -> "DatabaseManager":
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
        return cls._instance
    
    async def connect(self) -> None:
        """Initialize database connection with pooling."""
        try:
            logger.info("Connecting to MongoDB Atlas...")
            self._client = AsyncIOMotorClient(
                settings.MONGODB_URI,
                maxPoolSize=settings.MONGODB_MAX_POOL_SIZE,
                minPoolSize=settings.MONGODB_MIN_POOL_SIZE,
                waitQueueTimeoutMS=settings.MONGODB_WAIT_QUEUE_TIMEOUT_MS,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000,
            )
            # Verify connection
            await self._client.admin.command("ping")
            self._db = self._client.get_database(settings.MONGODB_DB_NAME)
            logger.info("✓ MongoDB connected successfully")
        except Exception as e:
            logger.error(f"✗ MongoDB connection failed: {str(e)}")
            raise DatabaseConnectionException()
    
    async def disconnect(self) -> None:
        """Close database connection."""
        if self._client is not None:
            self._client.close()
            logger.info("MongoDB disconnected")
    
    def get_db(self) -> AsyncIOMotorDatabase:
        """Get database instance."""
        if self._db is None:
            raise DatabaseConnectionException()
        return self._db
    
    async def health_check(self) -> bool:
        """Check database connectivity."""
        try:
            db = self.get_db()
            await db.command("ping")
            return True
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False


# Global instance
db_manager = DatabaseManager()