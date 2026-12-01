import uuid

import pytest
import requests

TIMEOUT = 2


def test_create_then_get_order(api_url):
    created = requests.post(f"{api_url}/orders", json={"item": "book", "quantity": 2}, timeout=TIMEOUT)
    assert created.status_code == 201
    assert created.headers["Content-Type"] == "application/json"
    order = created.json()
    assert order == {"id": "1", "item": "book", "quantity": 2}
    fetched = requests.get(f"{api_url}/orders/{order['id']}", timeout=TIMEOUT)
    assert fetched.status_code == 200
    assert fetched.json() == order


@pytest.mark.parametrize("payload", [
    {}, {"item": "", "quantity": 1}, {"item": "book", "quantity": 0},
    {"item": "book", "quantity": -1}, {"item": "book", "quantity": True},
    {"item": "book", "quantity": "2"}, ["book", 2],
])
def test_invalid_order_returns_422(api_url, payload):
    response = requests.post(f"{api_url}/orders", json=payload, timeout=TIMEOUT)
    assert response.status_code == 422
    assert response.json() == {"error": "invalid_order"}


def test_malformed_json_returns_400(api_url):
    response = requests.post(f"{api_url}/orders", data="{broken", timeout=TIMEOUT)
    assert response.status_code == 400
    assert response.json() == {"error": "invalid_json"}


def test_unknown_order_returns_404(api_url):
    response = requests.get(f"{api_url}/orders/999", timeout=TIMEOUT)
    assert response.status_code == 404
    assert response.json() == {"error": "not_found"}


def test_retry_with_same_key_reuses_order(api_url):
    key = str(uuid.uuid4())
    payload = {"item": "book", "quantity": 2}
    first = requests.post(f"{api_url}/orders", json=payload, headers={"Idempotency-Key": key}, timeout=TIMEOUT)
    retry = requests.post(f"{api_url}/orders", json=payload, headers={"Idempotency-Key": key}, timeout=TIMEOUT)
    assert first.status_code == 201
    assert retry.status_code == 200
    assert retry.json() == first.json()
    new_key = str(uuid.uuid4())
    new_purchase = requests.post(f"{api_url}/orders", json=payload, headers={"Idempotency-Key": new_key}, timeout=TIMEOUT)
    assert new_purchase.status_code == 201
    assert new_purchase.json()["id"] != first.json()["id"]


def test_same_key_with_different_payload_returns_conflict(api_url):
    key = str(uuid.uuid4())
    first = requests.post(f"{api_url}/orders", json={"item": "book", "quantity": 1}, headers={"Idempotency-Key": key}, timeout=TIMEOUT)
    conflict = requests.post(f"{api_url}/orders", json={"item": "pen", "quantity": 1}, headers={"Idempotency-Key": key}, timeout=TIMEOUT)
    assert first.status_code == 201
    assert conflict.status_code == 409
    assert conflict.json() == {"error": "idempotency_key_conflict"}
    stored = requests.get(f"{api_url}/orders/{first.json()['id']}", timeout=TIMEOUT)
    assert stored.status_code == 200
    assert stored.json() == first.json()
