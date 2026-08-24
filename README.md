# Indo Thai — Order Update & Position Maintaining Services

Take-home assessment implementation using **Python + FastAPI + HTTP**.

## Architecture

```text
order_updates.csv
       |
       v
+------------------------+
| Order Update Service   |
| - streams CSV rows     |
| - validates events     |
| - deduplicates IDs     |
| - throttles <= 50/sec  |
+-----------+------------+
            |
            | HTTP POST /events
            v
+------------------------+
| Position Service       |
| - thread-safe state    |
| - duplicate protection |
| - BUY/SELL calculation |
| - GET /position        |
+------------------------+