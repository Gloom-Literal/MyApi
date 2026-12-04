"""Юнит-тесты слоя БД."""

from app.database import get_db, mask_database_url


def test_mask_password_hides_secret():
    url = "postgresql://myuser:supersecret@db:5432/mydb"
    masked = mask_database_url(url)
    assert "supersecret" not in masked
    assert masked == "postgresql://myuser:***@db:5432/mydb"


def test_mask_password_without_credentials():
    assert mask_database_url("sqlite:///./app.db") == "sqlite:///./app.db"


def test_mask_password_user_without_password():
    url = "postgresql://myuser@db:5432/mydb"
    assert mask_database_url(url) == "postgresql://myuser@db:5432/mydb"


def test_get_db_yields_session_and_closes():
    generator = get_db()
    session = next(generator)
    assert session is not None
    assert session.is_active

    # Завершаем генератор — должен закрыть сессию без ошибок
    try:
        next(generator)
    except StopIteration:
        pass
