"""Юнит-тесты логирования HTTP-запросов (middleware)."""

import asyncio
import logging

import pytest
from starlette.requests import Request
from starlette.responses import Response

from app.main import log_requests


def _messages(records):
    return [r.getMessage() for r in records]


def _make_request(method="GET", path="/x"):
    return Request(
        {
            "type": "http",
            "method": method,
            "path": path,
            "headers": [],
            "query_string": b"",
        }
    )


def test_successful_request_logged_as_info(client, caplog):
    with caplog.at_level(logging.INFO, logger="app.main"):
        resp = client.get("/")

    assert resp.status_code == 200
    assert any("GET /" in msg and "200" in msg for msg in _messages(caplog.records))


def test_not_found_logged_as_warning(client, caplog):
    with caplog.at_level(logging.WARNING, logger="app.main"):
        resp = client.get("/items/999")

    assert resp.status_code == 404
    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert warnings
    assert any("404" in r.getMessage() for r in warnings)


def test_request_duration_logged(client, caplog):
    with caplog.at_level(logging.INFO, logger="app.main"):
        client.get("/health")

    assert any("ms)" in msg for msg in _messages(caplog.records))


def test_server_error_logged_as_error(caplog):
    async def call_next(request):
        return Response(status_code=503)

    with caplog.at_level(logging.ERROR, logger="app.main"):
        response = asyncio.run(log_requests(_make_request(), call_next))

    assert response.status_code == 503
    assert any(r.levelno == logging.ERROR for r in caplog.records)


def test_exception_in_handler_is_logged_and_reraised(caplog):
    async def call_next(request):
        raise RuntimeError("сбой обработчика")

    with caplog.at_level(logging.ERROR, logger="app.main"):
        with pytest.raises(RuntimeError):
            asyncio.run(log_requests(_make_request(), call_next))

    assert any(r.levelno == logging.ERROR for r in caplog.records)
