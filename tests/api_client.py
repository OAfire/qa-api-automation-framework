import requests


class ApiClient:
    def __init__(self, base_url, timeout=2):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def request(self, method, path, **kwargs):
        kwargs.setdefault("timeout", self.timeout)
        return requests.request(method, f"{self.base_url}{path}", **kwargs)

    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)

    def create_order(self, payload, idempotency_key=None):
        headers = {}
        if idempotency_key is not None:
            headers["Idempotency-Key"] = idempotency_key
        return self.post("/orders", json=payload, headers=headers)

    def get_order(self, order_id):
        return self.get(f"/orders/{order_id}")


def assert_order(payload, *, item=None, quantity=None):
    assert isinstance(payload, dict)
    assert set(payload) == {"id", "item", "quantity"}

    assert isinstance(payload["id"], str)
    assert payload["id"]

    assert isinstance(payload["item"], str)
    assert payload["item"]
    if item is not None:
        assert payload["item"] == item

    assert type(payload["quantity"]) is int
    assert payload["quantity"] > 0
    if quantity is not None:
        assert payload["quantity"] == quantity
