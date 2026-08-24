import argparse
import csv
import logging
import time
from pathlib import Path
from typing import Iterator

import httpx

from .config import OrderServiceConfig
from .models import OrderEvent
from .validation import ValidationErrorReason, validate_row


logger = logging.getLogger("order_update_service")


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def stream_csv_events(
    input_file: str,
    seen_event_ids: set[str],
) -> Iterator[OrderEvent]:
    """Read and validate one CSV row at a time."""
    path = Path(input_file)

    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        expected_fields = {
            "event_id",
            "symbol",
            "transaction_type",
            "quantity",
        }
        actual_fields = set(reader.fieldnames or [])
        missing_fields = expected_fields - actual_fields

        if missing_fields:
            raise ValueError(
                "CSV is missing required columns: "
                + ", ".join(sorted(missing_fields))
            )

        for row_number, row in enumerate(reader, start=2):
            try:
                event = validate_row(row)

                # Only a VALID occurrence wins. An invalid row with the same
                # ID does not block a later valid occurrence.
                if event.event_id in seen_event_ids:
                    logger.info(
                        "Rejected duplicate event_id=%s at row=%d",
                        event.event_id,
                        row_number,
                    )
                    continue

                seen_event_ids.add(event.event_id)

                logger.info(
                    "Accepted event_id=%s symbol=%s type=%s quantity=%d",
                    event.event_id,
                    event.symbol,
                    event.transaction_type,
                    event.quantity,
                )
                yield event

            except ValidationErrorReason as exc:
                logger.warning(
                    "Rejected row=%d reason=%s data=%s",
                    row_number,
                    exc,
                    row,
                )


def send_event(
    client: httpx.Client,
    service_url: str,
    event: OrderEvent,
) -> bool:
    try:
        response = client.post(
            f"{service_url.rstrip('/')}/events",
            json=event.model_dump(),
        )
        response.raise_for_status()

        logger.info("Successfully sent event_id=%s", event.event_id)
        return True

    except httpx.HTTPError as exc:
        logger.error(
            "Failed to send event_id=%s error=%s",
            event.event_id,
            exc,
        )
        return False


def process_file(config: OrderServiceConfig) -> None:
    config.validate()

    interval_seconds = 1.0 / config.max_events_per_second
    seen_event_ids: set[str] = set()

    with httpx.Client(timeout=config.timeout_seconds) as client:
        first_send = True

        for event in stream_csv_events(config.input_file, seen_event_ids):
            if not first_send:
                time.sleep(interval_seconds)

            send_event(client, config.service_url, event)
            first_send = False

    logger.info("Input processing complete")


def parse_args() -> OrderServiceConfig:
    parser = argparse.ArgumentParser(
        description="Stream order updates to the position service."
    )

    parser.add_argument("--input-file", required=True)
    parser.add_argument(
        "--service-url",
        default="http://127.0.0.1:8000",
    )
    parser.add_argument(
        "--max-events-per-second",
        type=float,
        default=50.0,
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=5.0,
    )

    args = parser.parse_args()

    return OrderServiceConfig(
        input_file=args.input_file,
        service_url=args.service_url,
        max_events_per_second=args.max_events_per_second,
        timeout_seconds=args.timeout,
    )


def main() -> None:
    configure_logging()

    try:
        process_file(parse_args())
    except Exception:
        logger.exception("Order Update Service stopped because of an error")
        raise


if __name__ == "__main__":
    main()
