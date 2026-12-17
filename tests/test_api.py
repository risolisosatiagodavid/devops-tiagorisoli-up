import json
import logging

import pytest
from fastapi.testclient import TestClient
from app.core.logging import JsonFormatter
from app.main import APP_VERSION
from app.main import app, inventory_repository


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture(autouse=True)
def clean_repository(client):
    inventory_repository.clear()
    yield

@pytest.fixture
def created_item(client):
    payload = {"name": "Mouse gamer", "price": 100.0, "quantity": 10}
    response = client.post("/items", json=payload)
    assert response.status_code == 201
    return response.json()

def test_root_serves_frontend(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert 'href="/static/styles.css"' in response.text
    assert 'src="/static/app.js"' in response.text
    assert 'id="refresh-products"' in response.text


def test_health_page(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert 'src="/static/health.js"' in response.text


def test_health_page_script_is_served(client):
    response = client.get("/static/health.js")

    assert response.status_code == 200
    assert "checkHealth" in response.text


def test_health_check(client):
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "inventory-api",
        "version": APP_VERSION,
    }


def test_http_request_log_is_structured_json(client, caplog):
    with caplog.at_level(logging.INFO, logger="inventory_api"):
        response = client.get("/items/99999")

    assert response.status_code == 404
    record = next(
        record
        for record in caplog.records
        if record.name == "inventory_api"
        and record.getMessage() == "HTTP request completed"
    )
    event = json.loads(JsonFormatter().format(record))

    assert event["timestamp"]
    assert event["level"] == "INFO"
    assert event["path"] == "/items/99999"
    assert event["status_code"] == 404
    assert event["method"] == "GET"
    assert event["duration_seconds"] >= 0
    assert len(event["trace_id"]) == 32
    assert len(event["span_id"]) == 16
    assert int(event["trace_id"], 16) > 0
    assert int(event["span_id"], 16) > 0


def test_inventory_ui_serves_frontend(client):
    response = client.get("/ui")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert 'href="/static/styles.css"' in response.text
    assert 'src="/static/app.js"' in response.text

def test_inventory_ui_serves_static_assets(client):
    response = client.get("/static/app.js")

    assert response.status_code == 200
    assert "loadProducts" in response.text

#POST
def test_create_item_success(client):
    item_data = {"name": "Teclado Mecanico", "price": 120.0, "quantity": 5}
    response = client.post("/items", json=item_data)

    assert response.status_code == 201
    res = response.json()
    assert "id" in res
    assert res["item"]["name"] == item_data["name"]
    assert client.get("/items").json()[str(res["id"])] == item_data

def test_create_item_invalid_data(client):
    item_data = {"name": "Mousepad gamer", "price": "invalid_price", "quantity": 10}
    response = client.post("/items", json=item_data)

    assert response.status_code == 422

@pytest.mark.parametrize(
    "payload",
    [
        {"name": "", "price": 10, "quantity": 1},
        {"name": "   ", "price": 10, "quantity": 1},
        {"name": "x" * 256, "price": 10, "quantity": 1},
        {"name": "Mouse", "price": -0.01, "quantity": 1},
        {"name": "Mouse", "price": 10, "quantity": -1},
        {"name": "Mouse", "price": 1_000_000_001, "quantity": 1},
        {"name": "Mouse", "price": 10, "quantity": 1_000_000_001},
        {"name": "Mouse", "price": 10, "quantity": 1.5},
        {"name": "Mouse", "price": 10, "quantity": 1, "unexpected": "x"},
        {"name": "Mouse", "price": 10},
    ],
)
def test_create_item_rejects_invalid_payload(client, payload):
    response = client.post("/items", content=json.dumps(payload), headers={"Content-Type": "application/json"})

    assert response.status_code == 422
    assert client.get("/items").json() == {}


def test_create_item_rejects_non_finite_price(client):
    # Infinity no es JSON estricto pero Python lo parsea: debe responder 422, no 500.
    response = client.post(
        "/items",
        content='{"name": "Mouse", "price": Infinity, "quantity": 1}',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert "input" not in response.text
    assert client.get("/items").json() == {}


def test_create_item_strips_name_whitespace(client):
    response = client.post("/items", json={"name": "  Mouse  ", "price": 0, "quantity": 0})

    assert response.status_code == 201
    assert response.json()["item"]["name"] == "Mouse"


#GET
def test_get_items_success(client):
    response = client.get("/items")
    assert response.status_code == 200
    assert isinstance(response.json(), dict)

def test_get_item_success(client, created_item):
    item_id = created_item["id"]
    response = client.get(f"/items/{item_id}")
    
    assert response.status_code == 200
    assert response.json() == created_item["item"]

def test_get_item_not_found(client):
    response = client.get("/items/99999")  
    assert response.status_code == 404
    assert response.json() == {"detail": "Item no encontrado"}


#PATCH
def test_update_item_success(client, created_item):
    item_id = created_item["id"]
    response = client.patch(f"/items/{item_id}", json={"price": 125.0})

    assert response.status_code == 200
    assert response.json() == {
        "name": "Mouse gamer",
        "price": 125.0,
        "quantity": 10,
    }

def test_update_item_not_found(client):
    response = client.patch("/items/99999", json={"price": 125.0})

    assert response.status_code == 404
    assert response.json() == {"detail": "Item no encontrado"}

def test_update_item_without_fields(client, created_item):
    item_id = created_item["id"]
    response = client.patch(f"/items/{item_id}", json={})

    assert response.status_code == 400
    assert response.json() == {"detail": "Debe enviar al menos un campo para actualizar"}

@pytest.mark.parametrize(
    "payload",
    [
        {"price": None},
        {"name": None},
        {"quantity": None},
        {"name": "Mouse", "price": None},
        {"name": ""},
        {"price": -1},
        {"quantity": -1},
        {"unexpected": "x"},
    ],
)
def test_update_item_rejects_invalid_payload(client, created_item, payload):
    item_id = created_item["id"]
    response = client.patch(f"/items/{item_id}", json=payload)

    assert response.status_code == 422
    assert client.get(f"/items/{item_id}").json() == created_item["item"]


def test_update_item_allows_partial_zero_values(client, created_item):
    item_id = created_item["id"]
    response = client.patch(f"/items/{item_id}", json={"quantity": 0, "price": 0})

    assert response.status_code == 200
    assert response.json() == {"name": "Mouse gamer", "price": 0.0, "quantity": 0}

#DELETE
def test_delete_item_success(client, created_item):
    item_id = created_item["id"]
    response = client.delete(f"/items/{item_id}")
    assert response.status_code == 204

def test_delete_item_not_found(client):
    response = client.delete("/items/99999")  
    assert response.status_code == 404
    assert response.json() == {"detail": "Item no encontrado"}
