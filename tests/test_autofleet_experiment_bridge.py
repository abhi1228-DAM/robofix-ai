import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autofleet_experiment_bridge import (
    EXPECTED_FIELDS,
    import_container_history,
    summarize_csv,
    summarize_rows,
)


def sample_row(run_id="run-1", outcome="ARRIVED", error="0.04"):
    return {
        "run_id": run_id,
        "started_at_utc": "2026-12-03T00:00:00+00:00",
        "ended_at_utc": "2026-12-03T00:00:05+00:00",
        "goal_x_m": "1.0", "goal_y_m": "2.0",
        "initial_x_m": "0.0", "initial_y_m": "0.0",
        "final_x_m": "0.98", "final_y_m": "2.0",
        "odometry_frame": "vehicle_blue/odom",
        "duration_s": "5.0", "path_length_m": "2.4",
        "final_error_m": error, "outcome": outcome,
        "odometry_samples": "51",
    }


class AutoFleetBridgeTests(unittest.TestCase):
    def test_summarizes_success_and_failure_without_claiming_improvement(self):
        report = summarize_rows([
            sample_row("a", "ARRIVED", "0.04"),
            sample_row("b", "TIMEOUT", "0.30"),
        ])
        self.assertEqual(report["status"], "AVAILABLE")
        self.assertEqual(report["run_count"], 2)
        self.assertEqual(report["success_rate_percent"], 50.0)
        self.assertEqual(report["outcome_counts"], {"ARRIVED": 1, "TIMEOUT": 1})
        self.assertEqual(report["mean_final_error_m"], 0.17)
        self.assertEqual(report["outcome_insights"][0]["outcome"], "TIMEOUT")
        self.assertIn("does not identify the cause", report["outcome_insights"][0]["interpretation"])
        self.assertIn("do not establish", report["limitations"])

    def test_rejects_non_finite_and_negative_rows(self):
        bad = sample_row("bad", "ARRIVED", "nan")
        negative = sample_row("negative", "ARRIVED", "-1")
        report = summarize_rows([bad, negative])
        self.assertEqual(report["status"], "INVALID")
        self.assertEqual(report["rejected_rows"], 2)

    def test_empty_history_is_not_reported_as_zero_percent_success(self):
        report = summarize_rows([])
        self.assertEqual(report["status"], "EMPTY")
        self.assertIsNone(report["success_rate_percent"])

    def test_reads_csv_and_checks_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runs.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=sorted(EXPECTED_FIELDS))
                writer.writeheader()
                writer.writerow(sample_row())
            report = summarize_csv(path)
            self.assertEqual(report["status"], "AVAILABLE")
            self.assertEqual(report["run_count"], 1)

    def test_invalid_schema_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.csv"
            path.write_text("run_id,outcome\na,ARRIVED\n", encoding="utf-8")
            self.assertEqual(summarize_csv(path)["status"], "INVALID")

    def test_container_copy_uses_fixed_read_only_source(self):
        def runner(args, **kwargs):
            self.assertEqual(args[:3], ["docker", "cp", "autofleet-desktop:/home/ubuntu/experiments/navigation_runs.csv"])
            self.assertTrue(kwargs["capture_output"])
            self.assertFalse(kwargs["check"])
            return type("Result", (), {"returncode": 1, "stderr": "No such file" , "stdout": ""})()
        report = import_container_history(docker_runner=runner)
        self.assertEqual(report["status"], "UNAVAILABLE")
        self.assertIn("No such file", report["reason"])

    def test_container_path_cannot_be_overridden(self):
        with self.assertRaises(ValueError):
            import_container_history(container_csv="/tmp/untrusted.csv")


if __name__ == "__main__":
    unittest.main()
