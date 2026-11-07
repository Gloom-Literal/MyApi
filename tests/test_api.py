"""Тесты API через TestClient."""

from app import crud, schemas


def test_root(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json() == {"message": "API работает"}


def test_create_item(client):
    resp = client.post("/items", json={"name": "Ноутбук", "price": 1500.0})
    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] > 0
    assert data["name"] == "Ноутбук"
    assert data["price"] == 1500.0


def test_create_item_validation_error(client):
    # пустое имя — ошибка валидации
    resp = client.post("/items", json={"name": "", "price": 1})
    assert resp.status_code == 422


def test_list_items(client, db):
    crud.create_item(db, schemas.ItemCreate(name="a"))
    crud.create_item(db, schemas.ItemCreate(name="b"))
    resp = client.get("/items")
    assert resp.status_code == 200
    names = [i["name"] for i in resp.json()]
    assert "a" in names and "b" in names


def test_get_item_404(client):
    resp = client.get("/items/999")
    assert resp.status_code == 404


def test_update_item(client, sample_item):
    resp = client.put(f"/items/{sample_item.id}", json={"name": "Новое имя", "price": 1.0})
    assert resp.status_code == 200
    assert resp.json()["name"] == "Новое имя"


def test_delete_item(client, sample_item):
    resp = client.delete(f"/items/{sample_item.id}")
    assert resp.status_code == 204
    assert client.get(f"/items/{sample_item.id}").status_code == 404


def test_delete_item_404(client):
    resp = client.delete("/items/999")
    assert resp.status_code == 404
