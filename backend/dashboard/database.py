"""Backward-compatible import for the dashboard database dependency."""

from backend.dependencies.db import get_main_db_session

get_session = get_main_db_session
