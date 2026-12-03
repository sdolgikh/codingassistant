"""Backward-compatible imports for the dashboard database dependency."""

from backend.dependencies.db import SessionFactory, engine, get_main_db_session

get_session = get_main_db_session
