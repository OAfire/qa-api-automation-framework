import uuid

import pytest
from api_client import assert_order


def test_create_then_get_order(api_client):
    created = api_client.create_order({"item": "book", "quantity": 2})
    assert created.status_code == 201
    assert created.headers["Content-Type"] == "application/json"

    order = created.json()
    assert_order(order, item="book", quantity=2)

    fetched = api_client.get_order(order["id"])
    assert fetched.status_code == 200
    assert fetched.json() == order


@pytest.mark.parametrize("payload", [
    {}, {"item": "", "quantity": 1}, {"item": "book", "quantity": 0},
    {"item": "book", "quantity": -1}, {"item": "book", "quantity": True},
    {"item": "book", "quantity": "2"}, ["book", 2],
])
def test_invalid_order_returns_422(api_client, payload):
    response = api_client.create_order(payload)
    assert response.status_code == 422
    assert response.json() == {"error": "invalid_order"}


def test_malformed_json_returns_400(api_client):
    response = api_client.post("/orders", data="{broken")
    assert response.status_code == 400
    assert response.json() == {"error": "invalid_json"}


def test_unknown_order_returns_404(api_client):
    response = api_client.get_order("999")
    assert response.status_code == 404
    assert response.json() == {"error": "not_found"}


def test_retry_with_same_key_reuses_order(api_client):
    key = str(uuid.uuid4())
    payload = {"item": "book", "quantity": 2}
    first = api_client.create_order(payload, idempotency_key=key)
    retry = api_client.create_order(payload, idempotency_key=key)

    assert first.status_code == 201
    assert retry.status_code == 200
    assert_order(first.json(), item="book", quantity=2)
    assert_order(retry.json(), item="book", quantity=2)
    assert retry.json() == first.json()

    new_key = str(uuid.uuid4())
    new_purchase = api_client.create_order(payload, idempotency_key=new_key)
    assert new_purchase.status_code == 201
    assert_order(new_purchase.json(), item="book", quantity=2)
    assert new_purchase.json()["id"] != first.json()["id"]


def test_same_key_with_different_payload_returns_conflict(api_client):
    key = str(uuid.uuid4())
    first = api_client.create_order(
        {"item": "book", "quantity": 1}, idempotency_key=key
    )
    conflict = api_client.create_order(
        {"item": "pen", "quantity": 1}, idempotency_key=key
    )

    assert first.status_code == 201
    assert_order(first.json(), item="book", quantity=1)
    assert conflict.status_code == 409
    assert conflict.json() == {"error": "idempotency_key_conflict"}

    stored = api_client.get_order(first.json()["id"])
    assert stored.status_code == 200
    assert stored.json() == first.json()
