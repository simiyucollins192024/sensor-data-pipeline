# Sensor Data Pipeline

A Python data engineering pipeline that ingests, cleans, transforms, and exports industrial sensor data. Built to simulate real-world data flows in engineering environments including weighbridges, industrial tanks, and IoT sensor networks.

---

## Pipeline Flow

```
Raw CSV → Ingest → Clean → Detect Anomalies → Export JSON
```

---

## Structure

```
sensor-data-pipeline/
├── pipeline/
│   ├── ingest.py      # Load CSV data, validate columns
│   ├── clean.py       # Remove invalid/missing values, parse types
│   ├── transform.py   # Z-score anomaly detection, summary stats
│   └── export.py      # Export records and summaries to JSON
│
├── tests/
│   └── test_pipeline.py   # Unit tests for all pipeline stages
│
└── data/
    └── sample_sensor_data.csv   # Sample industrial sensor readings
```

---

## Features

- **Ingest:** Loads CSV with schema validation
- **Clean:** Removes records with missing values, sentinel values (-999), and invalid timestamps
- **Transform:** Detects anomalies using Z-score per sensor; computes min/max/mean/stdev summaries
- **Export:** Outputs enriched records, summaries, and anomaly-only files to JSON

---

## Quick Start

```bash
# Install dependencies (none required beyond stdlib)
python --version  # Requires Python 3.8+

# Run the full pipeline
cd pipeline
python export.py

# Run tests
cd tests
python -m pytest test_pipeline.py -v
```

---

## Sample Output

```json
{
  "sensor_id": "S001",
  "timestamp": "2024-01-15T10:02:00",
  "value": 999.9,
  "unit": "celsius",
  "location": "Tank_A",
  "z_score": 3.8741,
  "is_anomaly": true,
  "severity": "critical"
}
```

---

## About

Built by **Collins Simiyu** — Technical Manager with 10+ years experience in industrial instrumentation, Weigh-In-Motion systems, and sensor networks across Kenya.

This pipeline draws on real-world experience processing weighbridge data, industrial sensor streams, and infrastructure monitoring systems.

---

## Tech Stack

- Python 3.8+
- Standard library only (csv, json, statistics, datetime)
- pytest for testing
