#!/usr/bin/env python3
"""
Database seeding script for IAC Impact Story Factory.
Creates necessary indexes and initial data.
"""
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent / "backend"))

from app.core.database import db_manager
from app.core.settings import settings
from app.services.auth import auth_service
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def create_indexes():
    """Create MongoDB indexes for optimal performance."""
    db = db_manager.get_db()
    
    # Stories collection indexes
    logger.info("Creating indexes for stories collection...")
    
    # Text search index on raw_text for full-text search
    await db.stories.create_index([
        ("raw_text", "text"),
        ("generated_narrative", "text"),
        ("region", "text")
    ], name="text_search_index")
    
    # Compound index for user queries with sorting
    await db.stories.create_index([
        ("user_id", 1),
        ("status", 1),
        ("created_at", -1)
    ], name="user_status_created_index")
    
    # Index for region-based filtering
    await db.stories.create_index([("region", 1)], name="region_index")
    
    # Index for status filtering
    await db.stories.create_index([("status", 1)], name="status_index")
    
    logger.info("✓ Stories indexes created")
    
    # Users collection indexes
    logger.info("Creating indexes for users collection...")
    
    # Unique index on email
    await db.users.create_index([("email", 1)], unique=True, name="email_unique_index")
    
    # Index for created_at sorting
    await db.users.create_index([("created_at", -1)], name="user_created_index")
    
    logger.info("✓ Users indexes created")


async def create_demo_user():
    """Create a demo user for testing."""
    db = db_manager.get_db()
    
    # Check if demo user exists
    existing = await db.users.find_one({"email": "demo@iac.org"})
    if existing:
        logger.info("Demo user already exists")
        return
    
    # Create demo user
    hashed_password = auth_service.hash_password("demo123")
    user_doc = {
        "email": "demo@iac.org",
        "hashed_password": hashed_password,
        "created_at": datetime.utcnow()
    }
    
    await db.users.insert_one(user_doc)
    logger.info("✓ Demo user created (demo@iac.org / demo123)")


async def main():
    """Main seeding function."""
    try:
        logger.info("🚀 Starting database seeding...")
        
        # Connect to database
        await db_manager.connect()
        
        # Create indexes
        await create_indexes()
        
        # Create demo user
        await create_demo_user()
        
        logger.info("✅ Database seeding completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Seeding failed: {str(e)}")
        raise
    finally:
        # Disconnect
        await db_manager.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
