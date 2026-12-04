import logging
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.database import Base, engine, get_db
from app.logging_config import setup_logging

# models импортируется, чтобы SQLAlchemy зарегистрировал таблицы перед create_all
assert models  # noqa: F401, S101 — использование только для регистрации моделей

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Запуск приложения")
    # Учебный вариант: create_all идемпотентен. В контейнере схема создаётся
    # миграциями Alembic (alembic upgrade head перед стартом uvicorn).
    Base.metadata.create_all(bind=engine)
    logger.debug("Таблицы БД созданы/проверены")
    yield
    logger.info("Приложение остановлено")


app = FastAPI(title="Homework API", lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Логирует каждый запрос: вход, результат и время выполнения."""
    start = time.perf_counter()
    logger.debug("--> %s %s", request.method, request.url.path)
    try:
        response = await call_next(request)
    except Exception:
        elapsed = (time.perf_counter() - start) * 1000
        logger.exception(
            "Ошибка при обработке %s %s (%.1f ms)",
            request.method,
            request.url.path,
            elapsed,
        )
        raise

    elapsed = (time.perf_counter() - start) * 1000
    message = "%s %s -> %s (%.1f ms)"
    args = (request.method, request.url.path, response.status_code, elapsed)
    if response.status_code >= 500:
        logger.error(message, *args)
    elif response.status_code >= 400:
        logger.warning(message, *args)
    else:
        logger.info(message, *args)
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.critical("Необработанная ошибка на %s: %s", request.url.path, exc, exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Внутренняя ошибка сервера"},
    )


@app.get("/")
def root():
    logger.debug("Запрос корневого эндпоинта")
    return {"message": "API работает"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/items", response_model=schemas.ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    logger.debug("Создание товара: name=%s", item.name)
    return crud.create_item(db, item)


@app.get("/items", response_model=list[schemas.ItemRead])
def list_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.debug("Список товаров: skip=%s limit=%s", skip, limit)
    return crud.get_items(db, skip=skip, limit=limit)


@app.get("/items/{item_id}", response_model=schemas.ItemRead)
def read_item(item_id: int, db: Session = Depends(get_db)):
    db_item = crud.get_item(db, item_id)
    if db_item is None:
        logger.warning("Товар id=%s не найден", item_id)
        raise HTTPException(status_code=404, detail="Товар не найден")
    return db_item


@app.put("/items/{item_id}", response_model=schemas.ItemRead)
def replace_item(item_id: int, item: schemas.ItemUpdate, db: Session = Depends(get_db)):
    db_item = crud.get_item(db, item_id)
    if db_item is None:
        logger.warning("Попытка обновить несуществующий товар id=%s", item_id)
        raise HTTPException(status_code=404, detail="Товар не найден")
    return crud.update_item(db, db_item, item)


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_item(item_id: int, db: Session = Depends(get_db)):
    db_item = crud.get_item(db, item_id)
    if db_item is None:
        logger.warning("Попытка удалить несуществующий товар id=%s", item_id)
        raise HTTPException(status_code=404, detail="Товар не найден")
    crud.delete_item(db, db_item)
