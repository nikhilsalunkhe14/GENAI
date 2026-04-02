"""Core application configuration."""
from app.core.settings import settings
from app.core.database import db_manager
from app.core.exceptions import *

__all__ = ["settings", "db_manager"]