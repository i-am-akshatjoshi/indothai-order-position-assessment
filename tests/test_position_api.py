from fastapi.testclient import TestClient

from position_service.main import app, store


client = TestClient(app)


def setup_function():
    # Reset module-level in-memory state between API tests.
    store._positions.clear()
    store._accepted_event_ids.clear()


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "UP"}


def test_get_position_response():
    response = client.get("/position")

    assert response.status_code == 200
    assert response.json() == {}


def test_buy_sell_and_zero_position_via_api():
    response = client.post(
        "/events",
        json={
            "event_id": "evt-1",
            "symbol": "RELIANCE",
            "transaction_type": "BUY",
            "quantity": 90,
        },
    )

    assert response.status_code == 202

    response = client.post(
        "/events",
        json={
            "event_id": "evt-2",
            "symbol": "RELIANCE",
            "transaction_type": "SELL",
            "quantity": 90,
        },
    )

    assert response.status_code == 202

    assert client.get("/position").json() == {
        "RELIANCE": 0
    }


def test_duplicate_event_is_ignored_via_api():
    payload = {
        "event_id": "evt-duplicate",
        "symbol": "TCS",
        "transaction_type": "BUY",
        "quantity": 75,
    }

    first = client.post("/events", json=payload)

    second = client.post(
        "/events",
        json={**payload, "quantity": 999},
    )

    assert first.status_code == 202
    assert second.status_code == 202

    assert second.json()["status"] == "duplicate_ignored"

    assert client.get("/position").json() == {
        "TCS": 75
    }


def test_invalid_transaction_type_is_rejected():
    response = client.post(
        "/events",
        json={
            "event_id": "evt-invalid",
            "symbol": "TCS",
            "transaction_type": "HOLD",
            "quantity": 10,
        },
    )

    assert response.status_code == 422


def test_invalid_quantities_are_rejected():
    for quantity in [0, -1]:
        response = client.post(
            "/events",
            json={
                "event_id": f"evt-{quantity}",
                "symbol": "TCS",
                "transaction_type": "BUY",
                "quantity": quantity,
            },
        )

        assert response.status_code == 422


def test_blank_event_id_and_symbol_are_rejected():
    response = client.post(
        "/events",
        json={
            "event_id": " ",
            "symbol": "TCS",
            "transaction_type": "BUY",
            "quantity": 10,
        },
    )

    assert response.status_code == 422

    response = client.post(
        "/events",
        json={
            "event_id": "evt-1",
            "symbol": " ",
            "transaction_type": "BUY",
            "quantity": 10,
        },
    )

    assert response.status_code == 422