"""
Basic healthcheck utility for production.
"""
import asyncio
from app.core.database import db_manager
from app.services.story_generation import story_service
import sys

async def main():
    try:
        await db_manager.connect()
        db_ok = await db_manager.health_check()
        ai_ok = await story_service.validate_api_connectivity()
        await db_manager.disconnect()
        if db_ok and ai_ok:
            print("OK")
            sys.exit(0)
        else:
            print("FAIL")
            sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())