"""Проверка, что в приложении используются все уровни логирования."""

import logging

import pytest

from app.logging_config import VALID_LEVELS, setup_logging


@pytest.fixture()
def demo_logger(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.delenv("LOG_FILE", raising=False)
    setup_logging()
    return logging.getLogger("demo")


def test_all_levels_emitted(demo_logger, caplog):
    with caplog.at_level(logging.DEBUG):
        demo_logger.debug("debug")
        demo_logger.info("info")
        demo_logger.warning("warning")
        demo_logger.error("error")
        demo_logger.critical("critical")

    levels = {record.levelname for record in caplog.records}
    assert set(VALID_LEVELS) <= levels


def test_debug_disabled_at_info_level(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "INFO")
    monkeypatch.delenv("LOG_FILE", raising=False)
    setup_logging()
    logger = logging.getLogger("demo.info")

    assert not logger.isEnabledFor(logging.DEBUG)
    assert logger.isEnabledFor(logging.INFO)
