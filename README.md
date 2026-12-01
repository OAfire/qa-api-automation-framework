# QA API Automation Framework

A portfolio project for API testing with Python, pytest, Requests, and Allure. The included order service runs locally, so the suite does not depend on a public demo API or an external account.

## Run

Requires Python 3.10 or later.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
ruff check .
python -m pytest -q --alluredir=allure-results
```

Each test starts a fresh local HTTP server on a free port. Requests are real HTTP calls. A shared API client keeps request setup and timeouts consistent across the suite. Tests assert status codes, JSON bodies, response headers, and the structure and types of successful order responses: a non-empty string ID, a non-empty string item name, and a positive integer quantity. `allure-results/` contains raw data for the optional Allure CLI (`allure serve allure-results`).

To explore the API manually, run `python -m qa_demo_api` and send requests to `http://127.0.0.1:8000`. Stop the server with Ctrl+C.

## Coverage

- Create an order and retrieve it by ID.
- Reject invalid order payloads and malformed JSON.
- Return 404 for an unknown order.
- Reuse an order for a retry with the same idempotency key.
- Treat a new key as a new purchase and reject key reuse with a different payload.
- Verify concurrent retries with one key create exactly one order.
- Verify successful order payload fields and data types.

## Current limits

Network failures, database persistence, authentication, and external-service integration are not covered yet. The API is in-memory and is intended as a repeatable local testing target. Dropped connections and database-backed behavior can be added in later stages.

## API contract

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Health check |
| POST | `/orders` | Create an order; optional `Idempotency-Key` header |
| GET | `/orders/{id}` | Retrieve an order |

A valid order body is `{"item": "book", "quantity": 2}`. This is a learning service with in-memory state, not a production order system. Persistence, concurrency checks, and richer reporting can be added in later changes.

The [test strategy](docs/TEST_STRATEGY.md) maps risks to automated cases and lists current limits. GitHub Actions is configured to run lint and the suite on Python 3.10 and 3.12 after the project is published. It uploads raw Allure results as workflow artifacts.
