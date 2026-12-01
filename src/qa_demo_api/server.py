"""Local order API used for repeatable HTTP tests."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from urllib.parse import urlparse


class OrderStore:
    def __init__(self):
        self.orders = {}
        self.keys = {}
        self.lock = Lock()

    def create(self, item, quantity, key):
        with self.lock:
            if key in self.keys:
                previous = self.keys[key]
                if (previous["item"], previous["quantity"]) != (item, quantity):
                    return 409, {"error": "idempotency_key_conflict"}
                return 200, previous.copy()
            order = {"id": str(len(self.orders) + 1), "item": item, "quantity": quantity}
            self.orders[order["id"]] = order
            if key:
                self.keys[key] = order
            return 201, order.copy()


def make_handler(store):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self, status, payload):
            body = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/health":
                return self.send_json(200, {"status": "ok"})
            if path.startswith("/orders/"):
                with store.lock:
                    order = store.orders.get(path.removeprefix("/orders/"))
                if order:
                    return self.send_json(200, order.copy())
            return self.send_json(404, {"error": "not_found"})

        def do_POST(self):
            if urlparse(self.path).path != "/orders":
                return self.send_json(404, {"error": "not_found"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 1 <= length <= 1024:
                    raise ValueError("invalid length")
                payload = json.loads(self.rfile.read(length))
            except (ValueError, json.JSONDecodeError):
                return self.send_json(400, {"error": "invalid_json"})
            if (not isinstance(payload, dict) or
                    not isinstance(payload.get("item"), str) or
                    not payload["item"].strip() or
                    type(payload.get("quantity")) is not int or
                    payload["quantity"] < 1):
                return self.send_json(422, {"error": "invalid_order"})
            status, result = store.create(payload["item"], payload["quantity"],
                                          self.headers.get("Idempotency-Key"))
            return self.send_json(status, result)

        def log_message(self, format, *args):
            pass

    return Handler


def create_server(host="127.0.0.1", port=0):
    return ThreadingHTTPServer((host, port), make_handler(OrderStore()))
