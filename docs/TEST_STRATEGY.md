# Test strategy

## Scope

The system under test is the included in-memory order API. The suite sends real HTTP requests over localhost with `requests`. A pytest fixture starts a new server and store for each case, keeping results independent and repeatable.

| Area | Expected result | Automated check |
| --- | --- | --- |
| Create order | `201` with a string ID, string item name, positive integer quantity, and submitted fields | `test_create_then_get_order` |
| Read order | `200` with the same order | `test_create_then_get_order` |
| Invalid payload | `422` with error code | `test_invalid_order_returns_422` |
| Malformed JSON | `400` with error code | `test_malformed_json_returns_400` |
| Unknown order | `404` with error code | `test_unknown_order_returns_404` |
| Same idempotency key and payload | `200`, original ID | `test_retry_with_same_key_reuses_order` |
| Same key, different payload | `409` | `test_same_key_with_different_payload_returns_conflict` |
| Concurrent retries | Exactly one `201`, one order ID | `test_concurrent_retries_create_one_order` |
| No key | Each POST creates a new order | `test_without_key_each_request_is_a_new_purchase` |

## Design choices

- Assert the response body as well as status; a successful HTTP status alone does not establish correct behavior.
- Use one `ApiClient` implementation for GET and POST setup, headers, base URL, and timeouts.
- Validate successful order payloads with `assert_order`: exact fields, non-empty string ID, non-empty string item, and positive integer quantity.
- Parameterize invalid bodies so each boundary case is reported separately.
- Give every network call a timeout, and close the test server after each case.
- Use a unique idempotency key per test. A new customer purchase uses a new key.
- Run the same suite on Python 3.10 and 3.12 in CI. The CI configuration is included but will only run after publication to GitHub.

## Limits and next steps

The API stores data in memory and has no authentication or database. It is an intentionally controlled learning target. Network-failure injection, dropped-connection retries, persistent database storage, authentication, and external-service integration are not currently covered. Contract field and type assertions are included; future work can add a formal schema and database-backed scenarios.
