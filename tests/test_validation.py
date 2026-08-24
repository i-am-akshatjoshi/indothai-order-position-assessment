import pytest

from order_update_service.validation import (
    ValidationErrorReason,
    validate_row,
)


def valid_row(**overrides):
    row = {
        "event_id": "evt-1",
        "symbol": "RELIANCE",
        "transaction_type": "BUY",
        "quantity": "90",
    }
    row.update(overrides)
    return row


def test_valid_buy_event_is_parsed():
    event = validate_row(valid_row())

    assert event.event_id == "evt-1"
    assert event.symbol == "RELIANCE"
    assert event.transaction_type == "BUY"
    assert event.quantity == 90


@pytest.mark.parametrize(
    "transaction_type",
    ["buy", "SELLX", "", None],
)
def test_invalid_transaction_type(transaction_type):
    with pytest.raises(ValidationErrorReason):
        validate_row(valid_row(transaction_type=transaction_type))


@pytest.mark.parametrize(
    "quantity",
    ["0", "-1", "1.5", "abc", "", "   ", None],
)
def test_invalid_quantity(quantity):
    with pytest.raises(ValidationErrorReason):
        validate_row(valid_row(quantity=quantity))


@pytest.mark.parametrize(
    "field",
    ["event_id", "symbol"],
)
def test_blank_required_string(field):
    with pytest.raises(ValidationErrorReason):
        validate_row(valid_row(**{field: "   "}))


def test_invalid_first_row_does_not_block_later_valid_event_with_same_id():
    with pytest.raises(ValidationErrorReason):
        validate_row(valid_row(quantity="0"))

    event = validate_row(valid_row(quantity="10"))
    assert event.event_id == "evt-1"
    assert event.quantity == 10
