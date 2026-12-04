"""Юнит-тесты настройки логирования."""

import logging

import pytest

from app.logging_config import VALID_LEVELS, setup_logging


def test_default_level_is_info(monkeypatch):
    monkeypatch.delenv("LOG_LEVEL", raising=False)
    setup_logging()
    assert logging.getLogger().level == logging.INFO


@pytest.mark.parametrize(
    "level_name, expected",
    [
        ("DEBUG", logging.DEBUG),
        ("debug", logging.DEBUG),
        ("WARNING", logging.WARNING),
        ("ERROR", logging.ERROR),
        ("CRITICAL", logging.CRITICAL),
    ],
)
def test_level_from_env(monkeypatch, level_name, expected):
    monkeypatch.setenv("LOG_LEVEL", level_name)
    setup_logging()
    assert logging.getLogger().level == expected


def test_invalid_level_falls_back_to_info(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "TRACE")
    setup_logging()
    assert logging.getLogger().level == logging.INFO


def test_all_valid_levels_defined():
    assert VALID_LEVELS == ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


def test_log_file_handler_created(monkeypatch, tmp_path):
    log_file = tmp_path / "app.log"
    monkeypatch.setenv("LOG_LEVEL", "INFO")
    monkeypatch.setenv("LOG_FILE", str(log_file))
    setup_logging()

    logging.getLogger("test.logger").info("сообщение в файл")
    for handler in logging.getLogger().handlers:
        handler.flush()

    assert log_file.exists()
    assert "сообщение в файл" in log_file.read_text(encoding="utf-8")


def test_stdout_handler_present(monkeypatch):
    monkeypatch.delenv("LOG_FILE", raising=False)
    setup_logging()
    assert any(isinstance(h, logging.StreamHandler) for h in logging.getLogger().handlers)
