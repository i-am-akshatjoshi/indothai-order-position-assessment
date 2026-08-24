from dataclasses import dataclass


@dataclass(frozen=True)
class OrderServiceConfig:
    input_file: str
    service_url: str
    max_events_per_second: float = 50.0
    timeout_seconds: float = 5.0

    def validate(self) -> None:
        if self.max_events_per_second <= 0:
            raise ValueError("max_events_per_second must be greater than 0")
        if self.max_events_per_second > 50:
            raise ValueError("max_events_per_second cannot exceed 50")
        if self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be greater than 0")
