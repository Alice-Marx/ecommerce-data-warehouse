from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src/python"))

import local_dq  # noqa: E402


class MockDataPipelineTest(unittest.TestCase):
    def generate(self, output_dir: Path) -> None:
        subprocess.run(
            [
                sys.executable,
                str(PROJECT_ROOT / "src/python/generate_mock_data.py"),
                "--output-dir", str(output_dir),
                "--days", "3",
                "--users", "20",
                "--products", "10",
                "--orders", "80",
                "--events", "300",
                "--seed", "7",
            ],
            check=True,
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
        )

    def test_generated_data_passes_quality_checks(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir)
            self.generate(data_dir)
            report = local_dq.validate_data(data_dir)
            self.assertEqual("PASS", report["status"], report["errors"])
            self.assertGreater(report["row_counts"]["orders.csv"], 0)

    def test_generator_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            first_dir = Path(first)
            second_dir = Path(second)
            self.generate(first_dir)
            self.generate(second_dir)
            self.assertEqual(
                (first_dir / "orders.csv").read_text(encoding="utf-8"),
                (second_dir / "orders.csv").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (first_dir / "behavior_events.jsonl").read_text(encoding="utf-8"),
                (second_dir / "behavior_events.jsonl").read_text(encoding="utf-8"),
            )

    def test_quality_check_detects_duplicate_primary_key(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir)
            self.generate(data_dir)
            orders_path = data_dir / "orders.csv"
            with orders_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.reader(handle))
            with orders_path.open("a", encoding="utf-8", newline="") as handle:
                csv.writer(handle).writerow(rows[1])
            report = local_dq.validate_data(data_dir)
            self.assertEqual("FAIL", report["status"])
            self.assertTrue(any(error["rule"] == "unique_key" for error in report["errors"]))

    def test_quality_check_detects_orphan_user(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir)
            self.generate(data_dir)
            orders_path = data_dir / "orders.csv"
            with orders_path.open("r", encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                fieldnames = reader.fieldnames
                rows = list(reader)
            rows[0]["user_id"] = "U_NOT_FOUND"
            with orders_path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            report = local_dq.validate_data(data_dir)
            self.assertEqual("FAIL", report["status"])
            self.assertTrue(any(error["rule"] == "referential_integrity" for error in report["errors"]))


if __name__ == "__main__":
    unittest.main()
