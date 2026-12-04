"""Тесты CRUD-функций напрямую (без HTTP)."""

import pytest

from app import crud, schemas


def test_create_item(db):
    item = crud.create_item(
        db, schemas.ItemCreate(name="Яблоко", description="Красное", price=10.5)
    )
    assert item.id is not None
    assert item.name == "Яблоко"
    assert item.price == 10.5


def test_get_item(db, sample_item):
    found = crud.get_item(db, sample_item.id)
    assert found is not None
    assert found.name == sample_item.name


def test_get_item_not_found(db):
    assert crud.get_item(db, 999) is None


def test_get_items_pagination(db):
    for i in range(5):
        crud.create_item(db, schemas.ItemCreate(name=f"item-{i}"))
    items = crud.get_items(db, skip=2, limit=2)
    assert [i.name for i in items] == ["item-2", "item-3"]


def test_update_item(db, sample_item):
    updated = crud.update_item(db, sample_item, schemas.ItemUpdate(name="Обновлён", price=5.0))
    assert updated.name == "Обновлён"
    assert updated.price == 5.0


def test_delete_item(db, sample_item):
    crud.delete_item(db, sample_item)
    assert crud.get_item(db, sample_item.id) is None


def test_create_item_db_error_rolls_back(db, monkeypatch):
    def broken_commit():
        raise RuntimeError("сбой БД")

    monkeypatch.setattr(db, "commit", broken_commit)
    with pytest.raises(RuntimeError):
        crud.create_item(db, schemas.ItemCreate(name="Ошибка"))


def test_update_item_db_error_rolls_back(db, sample_item, monkeypatch):
    def broken_commit():
        raise RuntimeError("сбой БД")

    monkeypatch.setattr(db, "commit", broken_commit)
    with pytest.raises(RuntimeError):
        crud.update_item(db, sample_item, schemas.ItemUpdate(name="Ошибка"))


def test_delete_item_db_error_rolls_back(db, sample_item, monkeypatch):
    def broken_commit():
        raise RuntimeError("сбой БД")

    monkeypatch.setattr(db, "commit", broken_commit)
    with pytest.raises(RuntimeError):
        crud.delete_item(db, sample_item)
