"""Демонстрация всех уровней логирования.

Запуск (из корня проекта):
    python -m scripts.logging_demo
    LOG_LEVEL=DEBUG python -m scripts.logging_demo
    LOG_LEVEL=WARNING LOG_FILE=demo.log python -m scripts.logging_demo

Настраивается через env-переменные:
    LOG_LEVEL — уровень логирования (DEBUG/INFO/WARNING/ERROR/CRITICAL)
    LOG_FILE  — если задан, логи дублируются в файл
"""

import logging
import sys

from app.logging_config import setup_logging

setup_logging()
logger = logging.getLogger("demo")

logger.debug("DEBUG — детальная отладочная информация")
logger.info("INFO — штатное событие приложения")
logger.warning("WARNING — потенциальная проблема, работа продолжается")
logger.error("ERROR — ошибка, операция не выполнена")
logger.critical("CRITICAL — критическая ошибка, требуется вмешательство")

# Сбрасываем буферы обработчиков, чтобы вывод гарантированно появился
for handler in logging.getLogger().handlers:
    handler.flush()

sys.exit(0)
