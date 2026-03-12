"""
export.py — Export processed pipeline results to JSON

Handles:
- Export enriched records to JSON
- Export summary statistics to JSON
- datetime serialization
"""

import json
import os
from datetime import datetime


def serialise(obj):
    """JSON serializer for non-serializable types like datetime."""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")


def export_records(records: list, output_path: str) -> None:
    """
    Export enriched sensor records to JSON.

    Args:
        records: list of enriched record dicts
        output_path: path to write JSON file
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, default=serialise)

    print(f"[export] {len(records)} records written to {output_path}")


def export_summary(summary: dict, output_path: str) -> None:
    """
    Export sensor summary statistics to JSON.

    Args:
        summary: dict of sensor summaries from transform.summarise_by_sensor
        output_path: path to write JSON file
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=serialise)

    print(f"[export] Summary for {len(summary)} sensors written to {output_path}")


def export_anomalies_only(records: list, output_path: str) -> None:
    """
    Export only anomalous records to a separate JSON file.

    Args:
        records: full list of enriched records
        output_path: path to write JSON file
    """
    anomalies = [r for r in records if r.get("is_anomaly")]
    export_records(anomalies, output_path)
    print(f"[export] {len(anomalies)} anomalies exported to {output_path}")


if __name__ == "__main__":
    from ingest import load_csv
    from clean import clean_records
    from transform import detect_anomalies, summarise_by_sensor

    raw = load_csv("../data/sample_sensor_data.csv")
    clean, rejected = clean_records(raw)
    enriched = detect_anomalies(clean)
    summary = summarise_by_sensor(enriched)

    export_records(enriched, "../data/output_records.json")
    export_summary(summary, "../data/output_summary.json")
    export_anomalies_only(enriched, "../data/output_anomalies.json")
