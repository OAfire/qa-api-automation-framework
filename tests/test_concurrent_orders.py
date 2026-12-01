"""A retry race must still represent one logical purchase."""

from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import requests


def test_concurrent_retries_create_one_order(api_url):
    key = str(uuid4())
    payload = {"item": "headphones", "quantity": 1}

    def create():
        return requests.post(
            f"{api_url}/orders",
            json=payload,
            headers={"Idempotency-Key": key},
            timeout=3,
        )

    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(lambda _: create(), range(8)))

    assert sorted(response.status_code for response in responses) == [200] * 7 + [201]
    assert len({response.json()["id"] for response in responses}) == 1


def test_without_key_each_request_is_a_new_purchase(api_url):
    payload = {"item": "headphones", "quantity": 1}
    first = requests.post(f"{api_url}/orders", json=payload, timeout=2)
    second = requests.post(f"{api_url}/orders", json=payload, timeout=2)

    assert first.status_code == second.status_code == 201
    assert first.json()["id"] != second.json()["id"]
