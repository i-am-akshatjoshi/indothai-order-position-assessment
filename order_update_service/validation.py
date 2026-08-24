from typing import Mapping

from .models import OrderEvent


class ValidationErrorReason(ValueError):
    """Raised when a CSV row violates the assessment event contract."""


def _required_string(row: Mapping[str, object], field: str) -> str:
    value = row.get(field)

    if value is None:
        raise ValidationErrorReason(f"{field} is missing")

    text = str(value)

    if not text.strip():
        raise ValidationErrorReason(
            f"{field} must be a non-empty string"
        )

    return text


def validate_row(row: Mapping[str, object]) -> OrderEvent:
    # Validate event ID
    event_id = _required_string(row, "event_id")

    # Validate symbol
    symbol = _required_string(row, "symbol")

    # Validate transaction type
    transaction_type = row.get("transaction_type")

    if transaction_type not in ("BUY", "SELL"):
        raise ValidationErrorReason(
            "transaction_type must be exactly BUY or SELL"
        )

    # Validate quantity
    raw_quantity = row.get("quantity")

    if raw_quantity is None:
        raise ValidationErrorReason("quantity is missing")

    quantity_text = str(raw_quantity).strip()

    if not quantity_text:
        raise ValidationErrorReason(
            "quantity must be a positive integer"
        )

    try:
        # Accept only integer representations such as:
        # 1, 10, 100
        #
        # Reject:
        # 10.0, 1e2, +10, -10, abc
        if not quantity_text.isdigit():
            raise ValueError

        quantity = int(quantity_text)

    except ValueError:
        raise ValidationErrorReason(
            "quantity must be a positive integer"
        ) from None

    if quantity <= 0:
        raise ValidationErrorReason(
            "quantity must be a positive integer"
        )

    # Create and return the validated event
    return OrderEvent(
        event_id=event_id,
        symbol=symbol,
        transaction_type=transaction_type,
        quantity=quantity,
    )