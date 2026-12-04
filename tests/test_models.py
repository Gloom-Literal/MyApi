"""Юнит-тесты ORM-моделей."""

from app import models


def test_item_defaults_after_commit(db):
    item = models.Item(name="Модель")
    db.add(item)
    db.commit()
    db.refresh(item)

    assert item.id is not None
    assert item.price == 0.0
    assert item.description is None
    assert item.created_at is not None


def test_item_repr(sample_item):
    text = repr(sample_item)
    assert "Item(" in text
    assert "Тестовый товар" in text


def test_item_tablename():
    assert models.Item.__tablename__ == "items"
