"""CRUD-операции над моделями."""

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas

logger = logging.getLogger(__name__)


def get_items(db: Session, skip: int = 0, limit: int = 100) -> list[models.Item]:
    logger.debug("Выборка товаров: skip=%s limit=%s", skip, limit)
    return list(db.scalars(select(models.Item).offset(skip).limit(limit)))


def get_item(db: Session, item_id: int) -> models.Item | None:
    logger.debug("Поиск товара по id=%s", item_id)
    return db.get(models.Item, item_id)


def create_item(db: Session, item: schemas.ItemCreate) -> models.Item:
    logger.debug("Создание товара: name=%s", item.name)
    db_item = models.Item(**item.model_dump())
    db.add(db_item)
    try:
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Ошибка БД при создании товара name=%s", item.name)
        raise
    db.refresh(db_item)
    logger.info("Товар создан: id=%s name=%s", db_item.id, db_item.name)
    return db_item


def update_item(db: Session, item: models.Item, data: schemas.ItemUpdate) -> models.Item:
    logger.debug("Обновление товара id=%s", item.id)
    for field, value in data.model_dump().items():
        setattr(item, field, value)
    try:
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Ошибка БД при обновлении товара id=%s", item.id)
        raise
    db.refresh(item)
    logger.info("Товар обновлён: id=%s", item.id)
    return item


def delete_item(db: Session, item: models.Item) -> None:
    logger.debug("Удаление товара id=%s", item.id)
    db.delete(item)
    try:
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Ошибка БД при удалении товара id=%s", item.id)
        raise
    logger.info("Товар удалён: id=%s", item.id)
