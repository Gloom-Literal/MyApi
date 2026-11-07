"""Настройка логирования (уровень задаётся через переменную окружения LOG_LEVEL).

Поддерживаются все стандартные уровни: DEBUG, INFO, WARNING, ERROR, CRITICAL.
Пример: LOG_LEVEL=DEBUG uvicorn app.main:app
"""

import logging
import os
import sys

VALID_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def setup_logging() -> None:
    """Настраивает корневой логгер по значению env-переменной LOG_LEVEL."""
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    if level_name not in VALID_LEVELS:
        # Ещё не настроено — печатаем и через fallback-конфигурацию
        logging.basicConfig(level=logging.INFO)
        logging.getLogger(__name__).warning(
            "Неизвестный LOG_LEVEL=%s, используются уровни: %s. Применён INFO",
            level_name,
            ", ".join(VALID_LEVELS),
        )
        level_name = "INFO"

    level = getattr(logging, level_name)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))

    root = logging.getLogger()
    root.setLevel(level)
    root.handlers.clear()
    root.addHandler(handler)

    # Приглушаем слишком болтливые сторонние логгеры
    logging.getLogger("uvicorn.access").setLevel(max(level, logging.WARNING))

    logging.getLogger(__name__).debug("Логирование настроено, уровень: %s", level_name)
