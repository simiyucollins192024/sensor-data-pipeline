"""Test suite for the sensor data pipeline"""

import sys
import os
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))

from ingest import load_from_list
from clean import clean_records
from transform import detect_anomalies, summarise_by_sensor


def make_record(sensor_id="S001", timestamp="2024-01-15T10:00:00",
                value="23.4", unit="celsius", location="Tank_A"):
    return {"sensor_id": sensor_id, "timestamp": timestamp,
            "value": value, "unit": unit, "location": location}


class TestIngest(unittest.TestCase):

    def test_load_valid_records(self):
        records = [make_record()]
        result = load_from_list(records)
        self.assertEqual(len(result), 1)

    def test_missing_field_raises(self):
        with self.assertRaises(ValueError):
            load_from_list([{"sensor_id": "S001"}])


class TestClean(unittest.TestCase):

    def test_valid_record_passes(self):
        clean, rejected = clean_records([make_record()])
        self.assertEqual(len(clean), 1)
        self.assertEqual(len(rejected), 0)

    def test_empty_value_rejected(self):
        _, rejected = clean_records([make_record(value="")])
        self.assertEqual(len(rejected), 1)
        self.assertIn("missing", rejected[0]["reject_reason"])

    def test_na_value_rejected(self):
        _, rejected = clean_records([make_record(value="N/A")])
        self.assertEqual(len(rejected), 1)

    def test_non_numeric_rejected(self):
        _, rejected = clean_records([make_record(value="abc")])
        self.assertEqual(len(rejected), 1)

    def test_sentinel_value_rejected(self):
        _, rejected = clean_records([make_record(value="-999")])
        self.assertEqual(len(rejected), 1)
        self.assertIn("sentinel", rejected[0]["reject_reason"])

    def test_value_cast_to_float(self):
        clean, _ = clean_records([make_record(value="23.4")])
        self.assertIsInstance(clean[0]["value"], float)

    def test_timestamp_parsed_to_datetime(self):
        clean, _ = clean_records([make_record()])
        self.assertIsInstance(clean[0]["timestamp"], datetime)

    def test_invalid_timestamp_rejected(self):
        _, rejected = clean_records([make_record(timestamp="not-a-date")])
        self.assertEqual(len(rejected), 1)

    def test_multiple_records_mixed(self):
        records = [
            make_record(value="23.4"),
            make_record(value=""),
            make_record(value="N/A"),
            make_record(value="25.1"),
        ]
        clean, rejected = clean_records(records)
        self.assertEqual(len(clean), 2)
        self.assertEqual(len(rejected), 2)


class TestTransform(unittest.TestCase):

    def _make_clean_records(self, values, sensor_id="S001"):
        raw = [make_record(sensor_id=sensor_id, value=str(v)) for v in values]
        clean, _ = clean_records(raw)
        return clean

    def test_anomaly_flagged(self):
        # One extreme outlier among tightly clustered normal values
        clean = self._make_clean_records([23.0, 23.0, 23.0, 23.0, 23.0, 23.0, 23.0, 23.0, 999.9])
        enriched = detect_anomalies(clean)
        anomalies = [r for r in enriched if r["is_anomaly"]]
        self.assertGreater(len(anomalies), 0)

    def test_no_anomaly_in_normal_data(self):
        clean = self._make_clean_records([23.0, 23.1, 23.2, 23.3, 23.4])
        enriched = detect_anomalies(clean)
        anomalies = [r for r in enriched if r["is_anomaly"]]
        self.assertEqual(len(anomalies), 0)

    def test_z_score_present(self):
        clean = self._make_clean_records([23.0, 23.1, 23.2])
        enriched = detect_anomalies(clean)
        for r in enriched:
            self.assertIn("z_score", r)

    def test_severity_field_present(self):
        clean = self._make_clean_records([23.0, 23.1, 23.2])
        enriched = detect_anomalies(clean)
        for r in enriched:
            self.assertIn(r["severity"], ["normal", "warning", "critical"])

    def test_summary_by_sensor(self):
        clean = self._make_clean_records([23.0, 24.0, 25.0])
        enriched = detect_anomalies(clean)
        summary = summarise_by_sensor(enriched)
        self.assertIn("S001", summary)
        self.assertEqual(summary["S001"]["count"], 3)
        self.assertEqual(summary["S001"]["min"], 23.0)
        self.assertEqual(summary["S001"]["max"], 25.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
