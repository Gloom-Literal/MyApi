"""Pydantic-схемы для валидации запросов/ответов."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ItemBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    price: float = Field(default=0.0, ge=0)


class ItemCreate(ItemBase):
    """Тело запроса на создание товара."""


class ItemUpdate(ItemBase):
    """Тело запроса на обновление товара (все поля обязательны)."""


class ItemRead(ItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
