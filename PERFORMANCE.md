# Performance Test Results

Test date: December 22, 2026

## Environment

- Local Docker deployment
- Django and Daphne ASGI
- PostgreSQL
- Redis
- Automatic cricket simulator

## Concurrent WebSocket Test

- Concurrent clients: 50
- Successful clients: 50
- Failed clients: 0
- Starting sequence: 945
- Correct ordered delivery: True
- Maximum delivery spread: 0.136 seconds
- Result: PASSED

## Reconnection Test

- Last received sequence: 951
- Disconnection duration: 12 seconds
- Missed sequences: 952, 953, 954, 955
- Recovered sequences: 952, 953, 954, 955
- Next delivery: 956
- Result: PASSED

## Automated Testing

- Total tests: 57
- Passed: 57
- Failed: 0

## Limitations

These results were measured in a local Docker environment.

Delivery spread measures the difference in arrival times
between clients, not absolute server-to-client latency.

Public deployment performance requires separate testing.

## Additional Reliability Tests

- Idle WebSocket connection: 90 seconds
- WebSocket ping response after idle period: Passed
- Five messages within ten seconds: Allowed
- Sixth message within ten seconds: Blocked
- Rate-limit recovery after ten seconds: Passed

All results were verified in the local Docker environment.
