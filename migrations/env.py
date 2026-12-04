"""Alembic: настройка окружения миграций."""

import logging
import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app import models  # noqa: F401 — регистрация моделей в Base.metadata
from app.database import Base, mask_database_url

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

logger = logging.getLogger("alembic.env")

# URL из окружения имеет приоритет над alembic.ini
db_url = os.getenv("DATABASE_URL", "sqlite:///./app.db")
config.set_main_option("sqlalchemy.url", db_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Режим offline: генерация SQL без подключения к БД."""
    logger.info("Миграции в offline-режиме для %s", mask_database_url(db_url))
    context.configure(
        url=db_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Режим online: подключение к БД и применение миграций."""
    logger.info("Миграции в online-режиме для %s", mask_database_url(db_url))
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        logger.debug("Соединение с БД установлено")
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()
    logger.info("Миграции применены")


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
