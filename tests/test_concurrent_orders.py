"""A retry race must still represent one logical purchase."""

from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from api_client import assert_order


def test_concurrent_retries_create_one_order(api_client):
    key = str(uuid4())
    payload = {"item": "headphones", "quantity": 1}

    def create():
        return api_client.create_order(payload, idempotency_key=key)

    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(lambda _: create(), range(8)))

    assert sorted(response.status_code for response in responses) == [200] * 7 + [201]

    for response in responses:
        assert_order(response.json(), item="headphones", quantity=1)

    assert len({response.json()["id"] for response in responses}) == 1


def test_without_key_each_request_is_a_new_purchase(api_client):
    payload = {"item": "headphones", "quantity": 1}
    first = api_client.create_order(payload)
    second = api_client.create_order(payload)

    assert first.status_code == second.status_code == 201
    assert_order(first.json(), item="headphones", quantity=1)
    assert_order(second.json(), item="headphones", quantity=1)
    assert first.json()["id"] != second.json()["id"]
