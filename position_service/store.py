from threading import RLock


class PositionStore:
    """
    Thread-safe in-memory state for positions and accepted event IDs.

    The same lock protects both maps so one event is applied atomically:
    duplicate check + position update happen as one critical section.
    """

    def __init__(self) -> None:
        self._positions: dict[str, int] = {}
        self._accepted_event_ids: set[str] = set()
        self._lock = RLock()

    def apply_event(
        self,
        event_id: str,
        symbol: str,
        transaction_type: str,
        quantity: int,
    ) -> bool:
        """
        Apply an event.

        Returns:
            True  -> event was applied
            False -> event_id was already processed
        """

        with self._lock:

            # Idempotency / duplicate protection
            if event_id in self._accepted_event_ids:
                return False

            # Get current position.
            # If symbol doesn't exist, starting position is 0.
            current_position = self._positions.get(symbol, 0)

            # Calculate new position.
            if transaction_type == "BUY":
                new_position = current_position + quantity

            elif transaction_type == "SELL":
                new_position = current_position - quantity

            else:
                raise ValueError(
                    "transaction_type must be BUY or SELL"
                )

            # Store updated position
            self._positions[symbol] = new_position

            # Mark event as processed
            self._accepted_event_ids.add(event_id)

            return True

    def snapshot(self) -> dict[str, int]:
        """
        Return a copy of the current positions.
        """
        with self._lock:
            return dict(self._positions)

    def accepted_event_count(self) -> int:
        """
        Return the number of successfully accepted events.
        """
        with self._lock:
            return len(self._accepted_event_ids)