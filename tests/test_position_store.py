from concurrent.futures import ThreadPoolExecutor

from position_service.store import PositionStore


def test_buy_and_sell_position_calculation():
    store = PositionStore()

    assert store.apply_event("1", "RELIANCE", "BUY", 100)
    assert store.apply_event("2", "RELIANCE", "SELL", 40)

    assert store.snapshot() == {"RELIANCE": 60}


def test_multiple_symbols_negative_and_zero_positions():
    store = PositionStore()

    store.apply_event("1", "TCS", "SELL", 75)
    store.apply_event("2", "INFY", "BUY", 50)
    store.apply_event("3", "INFY", "SELL", 50)

    assert store.snapshot() == {
        "TCS": -75,
        "INFY": 0,
    }


def test_duplicate_event_id_is_ignored():
    store = PositionStore()

    assert store.apply_event("evt-1", "TCS", "BUY", 100)
    assert not store.apply_event("evt-1", "TCS", "BUY", 999)

    assert store.snapshot() == {"TCS": 100}
    assert store.accepted_event_count() == 1


def test_concurrent_updates_are_thread_safe():
    store = PositionStore()

    def apply_event(index: int):
        return store.apply_event(
            f"evt-{index}",
            "RELIANCE",
            "BUY",
            1,
        )

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(apply_event, range(1000)))

    assert all(results)
    assert store.snapshot() == {"RELIANCE": 1000}


def test_concurrent_duplicate_event_ids_only_apply_once():
    store = PositionStore()

    def apply_duplicate(_):
        return store.apply_event(
            "same-event",
            "TCS",
            "BUY",
            100,
        )

    with ThreadPoolExecutor(max_workers=20) as executor:
        results = list(executor.map(apply_duplicate, range(100)))

    assert sum(results) == 1
    assert store.snapshot() == {"TCS": 100}
