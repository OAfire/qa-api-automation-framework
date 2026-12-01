from threading import Thread

import pytest
import requests
from api_client import ApiClient

from qa_demo_api.server import create_server


@pytest.fixture
def api_url():
    server = create_server()
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_port}"
    try:
        requests.get(f"{url}/health", timeout=2).raise_for_status()
        yield url
    finally:
        server.shutdown()
        thread.join(timeout=2)
        server.server_close()


@pytest.fixture
def api_client(api_url):
    return ApiClient(api_url)
