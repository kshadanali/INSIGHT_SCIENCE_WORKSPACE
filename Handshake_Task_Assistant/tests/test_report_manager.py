
import json
import tempfile
import unittest
from pathlib import Path

from Handshake_Task_Assistant.phase2.report_manager import ReportManager


class TestReportManager(unittest.TestCase):

    def setUp(self):
        self.manager = ReportManager()

        self.benchmark_result = {
            "pass_at_5": True,
            "solved_attempts": 1,
            "scored_failures": 4,
        }

        self.attempts = [
            {
                "attempt_id": "ATT-001",
                "stage": "pass2",
                "status": "PASS",
            },
            {
                "attempt_id": "ATT-002",
                "stage": "pass2",
                "status": "FAIL",
            },
        ]

        self.deep_review = {
            "deep_review_completed": True,
            "attempts_reviewed": 2,
        }

    def test_create_report(self):
        report = self.manager.create_report(
            "HS-PHYS-001",
            self.benchmark_result,
            self.attempts,
            self.deep_review,
        )

        self.assertEqual(report["task_id"], "HS-PHYS-001")
        self.assertEqual(report["attempt_count"], 2)
        self.assertIn("report_id", report)

    def test_report_is_added_to_history(self):
        self.manager.create_report(
            "HS-PHYS-001",
            self.benchmark_result,
            self.attempts,
        )

        self.assertEqual(len(self.manager.get_history()), 1)

    def test_filter_history_by_task_id(self):
        self.manager.create_report(
            "HS-PHYS-001",
            self.benchmark_result,
            self.attempts,
        )

        self.manager.create_report(
            "HS-PHYS-002",
            self.benchmark_result,
            self.attempts,
        )

        result = self.manager.get_history("HS-PHYS-001")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["task_id"], "HS-PHYS-001")

    def test_get_report_by_id(self):
        report = self.manager.create_report(
            "HS-PHYS-001",
            self.benchmark_result,
            self.attempts,
        )

        result = self.manager.get_report(report["report_id"])

        self.assertEqual(result["task_id"], "HS-PHYS-001")

    def test_unknown_report_raises_error(self):
        with self.assertRaises(KeyError):
            self.manager.get_report("UNKNOWN")

    def test_rejects_empty_task_id(self):
        with self.assertRaises(ValueError):
            self.manager.create_report(
                "",
                self.benchmark_result,
                self.attempts,
            )

    def test_rejects_invalid_benchmark_result(self):
        with self.assertRaises(TypeError):
            self.manager.create_report(
                "HS-PHYS-001",
                "invalid",
                self.attempts,
            )

    def test_rejects_invalid_attempts(self):
        with self.assertRaises(TypeError):
            self.manager.create_report(
                "HS-PHYS-001",
                self.benchmark_result,
                "invalid",
            )

    def test_rejects_invalid_deep_review(self):
        with self.assertRaises(TypeError):
            self.manager.create_report(
                "HS-PHYS-001",
                self.benchmark_result,
                self.attempts,
                "invalid",
            )

    def test_export_report(self):
        report = self.manager.create_report(
            "HS-PHYS-001",
            self.benchmark_result,
            self.attempts,
            self.deep_review,
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "report.json"

            returned_path = self.manager.export_report(
                report["report_id"],
                str(output),
            )

            self.assertTrue(Path(returned_path).exists())

            data = json.loads(
                output.read_text(encoding="utf-8")
            )

            self.assertEqual(data["task_id"], "HS-PHYS-001")

    def test_export_history(self):
        self.manager.create_report(
            "HS-PHYS-001",
            self.benchmark_result,
            self.attempts,
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "history.json"

            returned_path = self.manager.export_history(str(output))

            self.assertTrue(Path(returned_path).exists())

            data = json.loads(
                output.read_text(encoding="utf-8")
            )

            self.assertEqual(len(data), 1)

    def test_summary(self):
        self.manager.create_report(
            "HS-PHYS-001",
            self.benchmark_result,
            self.attempts,
        )

        self.manager.create_report(
            "HS-PHYS-002",
            self.benchmark_result,
            self.attempts,
        )

        summary = self.manager.get_summary()

        self.assertEqual(summary["total_reports"], 2)
        self.assertEqual(summary["unique_tasks"], 2)

    def test_empty_history_summary(self):
        summary = self.manager.get_summary()

        self.assertEqual(summary["total_reports"], 0)
        self.assertEqual(summary["unique_tasks"], 0)


if __name__ == "__main__":
    unittest.main()
