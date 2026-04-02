"""
Database migrations and seeding script.
"""
import asyncio
import logging
from datetime import datetime, timedelta
from app.core.database import db_manager
from app.core.settings import settings

logger = logging.getLogger(__name__)


async def create_indexes() -> None:
    """Create required database indexes."""
    db = db_manager.get_db()
    logger.info("Creating database indexes...")
    
    # Users collection indexes
    await db.users.create_index("email", unique=True)
    logger.info("✓ Created index: users.email")
    
    # Stories collection indexes
    await db.stories.create_index("user_id")
    logger.info("✓ Created index: stories.user_id")
    
    await db.stories.create_index("created_at")
    logger.info("✓ Created index: stories.created_at")
    
    await db.stories.create_index("status")
    logger.info("✓ Created index: stories.status")
    
    await db.stories.create_index("region")
    logger.info("✓ Created index: stories.region")
    
    # TTL index for temporary data (90 days)
    await db.stories.create_index(
        "created_at",
        expireAfterSeconds=90*24*60*60,
        name="ttl_stories",
    )
    logger.info("✓ Created TTL index: stories.created_at (90 days)")
    
    # Text search index
    await db.stories.create_index([("raw_text", "text"), ("generated_narrative", "text")])
    logger.info("✓ Created text index: stories (raw_text, generated_narrative)")


async def seed_data() -> None:
    """Seed initial data (optional)."""
    db = db_manager.get_db()
    logger.info("Checking if seeding is needed...")
    
    user_count = await db.users.count_documents({})
    if user_count == 0:
        logger.info("No users found. Skipping seed (register manually).")
    else:
        logger.info(f"Database already has {user_count} users. Skipping seed.")


async def run_migrations() -> None:
    """Run all migrations."""
    try:
        logger.info("Starting database migrations...")
        await db_manager.connect()
        
        await create_indexes()
        await seed_data()
        
        logger.info("✓ All migrations completed successfully")
    except Exception as e:
        logger.error(f"✗ Migration failed: {str(e)}")
        raise
    finally:
        await db_manager.disconnect()


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    asyncio.run(run_migrations())