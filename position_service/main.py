import logging

from fastapi import FastAPI, HTTPException

from .models import OrderEvent
from .store import PositionStore


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("position_service")

app = FastAPI(
    title="Position Maintaining Service",
    version="1.0.0",
)

store = PositionStore()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "UP"}


@app.post("/events", status_code=202)
def receive_event(event: OrderEvent) -> dict[str, object]:
    try:
        applied = store.apply_event(
            event_id=event.event_id,
            symbol=event.symbol,
            transaction_type=event.transaction_type,
            quantity=event.quantity,
        )

        if not applied:
            logger.info(
                "Duplicate event ignored event_id=%s",
                event.event_id,
            )
            return {
                "status": "duplicate_ignored",
                "event_id": event.event_id,
            }

        logger.info(
            "Applied event_id=%s symbol=%s type=%s quantity=%d",
            event.event_id,
            event.symbol,
            event.transaction_type,
            event.quantity,
        )

        return {
            "status": "accepted",
            "event_id": event.event_id,
        }

    except Exception as exc:
        logger.exception("Failed to process event_id=%s", event.event_id)
        raise HTTPException(
            status_code=500,
            detail="Internal error while processing event",
        ) from exc


@app.get("/position")
def get_positions() -> dict[str, int]:
    return store.snapshot()
