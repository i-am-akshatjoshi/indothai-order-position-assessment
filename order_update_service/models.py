from pydantic import BaseModel, ConfigDict


class OrderEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str
    symbol: str
    transaction_type: str
    quantity: int
