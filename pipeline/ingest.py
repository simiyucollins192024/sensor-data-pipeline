"""
ingest.py — Load raw sensor data from CSV

Handles:
- File reading
- Basic validation of required columns
- Returns raw list of records
"""

import csv
import os
from datetime import datetime


REQUIRED_COLUMNS = {"sensor_id", "timestamp", "value", "unit", "location"}


def load_csv(filepath: str) -> list:
    """
    Load sensor data from a CSV file.

    Args:
        filepath: path to the CSV file

    Returns:
        list of raw row dicts

    Raises:
        FileNotFoundError: if file does not exist
        ValueError: if required columns are missing
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Data file not found: {filepath}")

    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        columns = set(reader.fieldnames or [])

        missing = REQUIRED_COLUMNS - columns
        if missing:
            raise ValueError(f"CSV missing required columns: {missing}")

        records = [dict(row) for row in reader]

    print(f"[ingest] Loaded {len(records)} records from {filepath}")
    return records


def load_from_list(records: list) -> list:
    """
    Accept raw list of dicts directly (for testing or streaming input).

    Args:
        records: list of dicts with sensor fields

    Returns:
        same list validated for required keys
    """
    for i, record in enumerate(records):
        missing = REQUIRED_COLUMNS - set(record.keys())
        if missing:
            raise ValueError(f"Record {i} missing fields: {missing}")
    return records


if __name__ == "__main__":
    data = load_csv("../data/sample_sensor_data.csv")
    print(f"First record: {data[0]}")

