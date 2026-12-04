"""Юнит-тесты Pydantic-схем."""

import pytest
from pydantic import ValidationError

from app import schemas


def test_item_create_defaults():
    item = schemas.ItemCreate(name="Товар")
    assert item.price == 0.0
    assert item.description is None


def test_item_create_empty_name_rejected():
    with pytest.raises(ValidationError):
        schemas.ItemCreate(name="")


def test_item_create_negative_price_rejected():
    with pytest.raises(ValidationError):
        schemas.ItemCreate(name="Товар", price=-1)


def test_item_create_name_too_long_rejected():
    with pytest.raises(ValidationError):
        schemas.ItemCreate(name="x" * 201)


def test_item_read_from_orm(sample_item):
    read = schemas.ItemRead.model_validate(sample_item)
    assert read.id == sample_item.id
    assert read.name == sample_item.name
    assert read.created_at == sample_item.created_at
