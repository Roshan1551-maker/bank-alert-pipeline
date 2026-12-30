import json
from pathlib import Path

RAW_PATH = Path("data/raw/api_response.json")


def generate_mock_api_response(output_path: Path = RAW_PATH) -> Path:
  output_path.parent.mkdir(parents=True, exist_ok=True)
  payload = {
      "request_id": "req-20261229-001",
      "source": "internal-fraud-api-v1",
      "alerts": [
          {
              "alert_id": "ALT-1001",
              "account_number": "4532891044219087",
              "customer_email": "alex.rivera@example.com",
              "amount": 120.50,
              "channel": "CARD",
              "country": "US",
              "timestamp": "2026-12-29T10:01:00Z",
          },
          {
              "alert_id": "ALT-1002",
              "account_number": "4532891044219087",
              "customer_email": "alex.rivera@example.com",
              "amount": 4850.00,
              "channel": "WIRE",
              "country": "GB",
              "timestamp": "2026-12-29T10:04:00Z",
          },
          {
              "alert_id": "ALT-1002",
              "account_number": "4532891044219087",
              "customer_email": "alex.rivera@example.com",
              "amount": 4850.00,
              "channel": "wire",
              "country": "gb",
              "timestamp": "2026-12-29T10:04:00Z",
          },
          {
              "alert_id": "ALT-1003",
              "account_number": "4916772311093341",
              "customer_email": "sam.patel@example.com",
              "amount": None,
              "channel": "ACH",
              "country": "US",
              "timestamp": "2026-12-29T10:08:00Z",
          },
          {
              "alert_id": "ALT-1004",
              "account_number": "4916772311093341",
              "customer_email": "sam.patel@example.com",
              "amount": 310.00,
              "channel": "CARD",
              "country": "US",
              "timestamp": "2026-12-29T10:15:00Z",
          },
      ],
  }
  with output_path.open("w", encoding="utf-8") as handle:
    json.dump(payload, handle, indent=2)
  return output_path


if __name__ == "__main__":
  saved = generate_mock_api_response()
  print(f"Wrote synthetic API JSON to {saved}")
