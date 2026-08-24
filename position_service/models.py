from pydantic import BaseModel, ConfigDict, Field, field_validator


class OrderEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str = Field(min_length=1)
    symbol: str = Field(min_length=1)
    transaction_type: str
    quantity: int

    @field_validator("event_id", "symbol")
    @classmethod
    def validate_non_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must be a non-empty string")
        return value

    @field_validator("transaction_type")
    @classmethod
    def validate_transaction_type(cls, value: str) -> str:
        if value not in {"BUY", "SELL"}:
            raise ValueError(
                "transaction_type must be exactly BUY or SELL"
            )
        return value

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("quantity must be positive")
        return value