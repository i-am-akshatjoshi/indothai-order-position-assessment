# Architecture Notes

## Service boundary

The Order Update Service owns:
- CSV streaming
- row validation
- first-valid-ID deduplication for the input stream
- throttling
- HTTP delivery/logging

The Position Maintaining Service owns:
- authoritative in-memory position state
- event-id idempotency
- the `/position` read API

## Position calculation

```text
BUY  => position += quantity
SELL => position -= quantity
```

A symbol is inserted into the map when its first accepted event is applied, even if its resulting position is zero.

## Concurrency

`PositionStore.apply_event()` performs duplicate checking and position mutation while holding one `RLock`. `snapshot()` also uses the same lock. This makes updates and API reads safe when they occur concurrently.

## Failure semantics

The HTTP client has a configurable timeout. Connection errors and non-2xx responses are logged. The assessment explicitly puts durable delivery outside scope, so this solution does not add a broker, database or persistent retry queue.
