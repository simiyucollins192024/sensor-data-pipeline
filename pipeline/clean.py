"""
clean.py — Clean and validate raw sensor records

Handles:
- Remove records with missing or invalid values
- Parse timestamps to datetime objects
- Cast value field to float
- Flag and remove obvious outliers (e.g. -999, N/A)
"""

from datetime import datetime


INVALID_VALUE_MARKERS = {"", "n/a", "null", "none", "nan", "-"}


def clean_records(records: list) -> tuple:
    """
    Clean raw sensor records.

    Args:
        records: list of raw dicts from ingest

    Returns:
        tuple of (cleaned_records, rejected_records)
        - cleaned_records: valid records with parsed types
        - rejected_records: dicts with original record + reason
    """
    cleaned = []
    rejected = []

    for record in records:
        raw_value = str(record.get("value", "")).strip().lower()

        # Reject missing or invalid value markers
        if raw_value in INVALID_VALUE_MARKERS:
            rejected.append({**record, "reject_reason": "missing or invalid value"})
            continue

        # Try parsing value as float
        try:
            value = float(raw_value)
        except ValueError:
            rejected.append({**record, "reject_reason": f"non-numeric value: {raw_value}"})
            continue

        # Reject sentinel outlier values
        if value <= -900:
            rejected.append({**record, "reject_reason": f"sentinel outlier value: {value}"})
            continue

        # Try parsing timestamp
        try:
            timestamp = datetime.fromisoformat(record["timestamp"])
        except (ValueError, KeyError):
            rejected.append({**record, "reject_reason": "invalid timestamp"})
            continue

        cleaned.append({
            "sensor_id": record["sensor_id"].strip(),
            "timestamp": timestamp,
            "value": value,
            "unit": record["unit"].strip(),
            "location": record["location"].strip(),
        })

    print(f"[clean] {len(cleaned)} valid, {len(rejected)} rejected")
    return cleaned, rejected


if __name__ == "__main__":
    from ingest import load_csv
    raw = load_csv("../data/sample_sensor_data.csv")
    clean, bad = clean_records(raw)
    print(f"Sample clean record: {clean[0]}")
    print(f"Sample rejected: {bad[0] if bad else 'none'}")
