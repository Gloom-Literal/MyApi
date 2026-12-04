"""Подключение к базе данных (SQLAlchemy)."""

import logging
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

logger = logging.getLogger(__name__)

# URL берём из окружения (docker-compose передаёт DATABASE_URL),
# по умолчанию — SQLite для локальной разработки.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")


def mask_database_url(url: str) -> str:
    """Скрывает пароль в строке подключения перед логированием."""
    if "://" not in url or "@" not in url:
        return url
    scheme, rest = url.split("://", 1)
    credentials, host = rest.rsplit("@", 1)
    if ":" in credentials:
        user = credentials.split(":", 1)[0]
        credentials = f"{user}:***"
    return f"{scheme}://{credentials}@{host}"


# check_same_thread нужен только для SQLite
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

logger.info("Подключение к базе данных: %s", mask_database_url(DATABASE_URL))

engine = create_engine(DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Базовый класс для всех ORM-моделей."""


def get_db():
    """FastAPI-зависимость: выдаёт сессию БД и закрывает её после запроса."""
    logger.debug("Открытие сессии БД")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        logger.debug("Сессия БД закрыта")
