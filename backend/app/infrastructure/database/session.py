from functools import lru_cache

from app.core.config import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@lru_cache
def get_engine():
    return create_engine(
        settings.database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )

@lru_cache
def get_session_factory():
    return sessionmaker(
        bind=get_engine(),
        autoflush=False,
        expire_on_commit=False,
    )
