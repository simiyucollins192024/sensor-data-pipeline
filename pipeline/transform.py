"""
transform.py — Transform and enrich cleaned sensor data

Handles:
- Compute per-sensor rolling statistics (mean, std)
- Detect anomalies using Z-score method
- Add anomaly flag and severity to each record
- Compute summary statistics per sensor
"""

import statistics


ANOMALY_THRESHOLD = 2.5  # Z-score threshold for anomaly detection


def detect_anomalies(records: list) -> list:
    """
    Detect anomalous sensor readings using Z-score per sensor.

    A reading is flagged as anomalous if its Z-score > ANOMALY_THRESHOLD.

    Args:
        records: list of cleaned sensor dicts

    Returns:
        list of records with added fields:
        - is_anomaly (bool)
        - z_score (float or None)
        - severity (str): "normal", "warning", "critical"
    """
    # Group values by sensor_id
    sensor_values = {}
    for r in records:
        sensor_values.setdefault(r["sensor_id"], []).append(r["value"])

    # Compute mean and stdev per sensor
    sensor_stats = {}
    for sid, values in sensor_values.items():
        if len(values) >= 2:
            mean = statistics.mean(values)
            stdev = statistics.stdev(values)
            sensor_stats[sid] = {"mean": mean, "stdev": stdev}
        else:
            sensor_stats[sid] = {"mean": values[0], "stdev": 0}

    # Annotate records
    enriched = []
    for r in records:
        sid = r["sensor_id"]
        stats = sensor_stats[sid]
        mean = stats["mean"]
        stdev = stats["stdev"]

        if stdev == 0:
            z_score = 0.0
        else:
            z_score = abs((r["value"] - mean) / stdev)

        is_anomaly = z_score > ANOMALY_THRESHOLD

        if z_score <= 1.0:
            severity = "normal"
        elif z_score <= ANOMALY_THRESHOLD:
            severity = "warning"
        else:
            severity = "critical"

        enriched.append({
            **r,
            "z_score": round(z_score, 4),
            "is_anomaly": is_anomaly,
            "severity": severity,
        })

    anomaly_count = sum(1 for r in enriched if r["is_anomaly"])
    print(f"[transform] {anomaly_count} anomalies detected out of {len(enriched)} records")
    return enriched


def summarise_by_sensor(records: list) -> dict:
    """
    Compute summary statistics per sensor.

    Returns:
        dict keyed by sensor_id with min, max, mean, count, anomaly_count
    """
    sensor_data = {}
    for r in records:
        sid = r["sensor_id"]
        sensor_data.setdefault(sid, []).append(r)

    summary = {}
    for sid, readings in sensor_data.items():
        values = [r["value"] for r in readings]
        summary[sid] = {
            "sensor_id": sid,
            "unit": readings[0]["unit"],
            "location": readings[0]["location"],
            "count": len(values),
            "min": round(min(values), 4),
            "max": round(max(values), 4),
            "mean": round(statistics.mean(values), 4),
            "anomaly_count": sum(1 for r in readings if r.get("is_anomaly")),
        }

    return summary


if __name__ == "__main__":
    from ingest import load_csv
    from clean import clean_records
    raw = load_csv("../data/sample_sensor_data.csv")
    clean, _ = clean_records(raw)
    enriched = detect_anomalies(clean)
    summary = summarise_by_sensor(enriched)
    for sid, stats in summary.items():
        print(stats)
