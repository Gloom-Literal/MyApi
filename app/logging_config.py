"""Настройка логирования (уровень задаётся через переменную окружения LOG_LEVEL).

Поддерживаются все стандартные уровни: DEBUG, INFO, WARNING, ERROR, CRITICAL.
Дополнительно можно указать LOG_FILE — тогда логи пишутся и в файл.

Примеры:
    LOG_LEVEL=DEBUG uvicorn app.main:app
    LOG_LEVEL=WARNING LOG_FILE=app.log uvicorn app.main:app
"""

import logging
import os
import sys

VALID_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

logger = logging.getLogger(__name__)


def setup_logging() -> None:
    """Настраивает корневой логгер по значениям env-переменных LOG_LEVEL и LOG_FILE."""
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    if level_name not in VALID_LEVELS:
        # Ещё не настроено — печатаем через временную конфигурацию
        logging.basicConfig(level=logging.INFO)
        logger.warning(
            "Неизвестный LOG_LEVEL=%s, доступны: %s. Применён INFO",
            level_name,
            ", ".join(VALID_LEVELS),
        )
        level_name = "INFO"

    level = getattr(logging, level_name)
    formatter = logging.Formatter(LOG_FORMAT)

    root = logging.getLogger()
    root.setLevel(level)
    root.handlers.clear()

    # Всегда пишем в stdout
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    root.addHandler(stream_handler)

    # Опционально дублируем в файл (LOG_FILE)
    log_file = os.getenv("LOG_FILE")
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        root.addHandler(file_handler)

    # Приглушаем слишком болтливые сторонние логгеры
    logging.getLogger("uvicorn.access").setLevel(max(level, logging.WARNING))

    logger.debug("Логирование настроено: уровень=%s, файл=%s", level_name, log_file or "-")
