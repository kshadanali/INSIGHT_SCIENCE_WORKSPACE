
"""Unit tests for Phase 2 Attempt Manager."""

import json
import tempfile
import unittest
from pathlib import Path

from Handshake_Task_Assistant.phase2.attempt_manager import AttemptManager


class TestAttemptManager(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.manager = AttemptManager(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_record_pass_attempt(self):
        record = self.manager.record_attempt(
            "HS-PHYS-001", "pass2", 1, "PASS"
        )
        self.assertEqual(record["status"], "PASS")
        self.assertTrue(record["attempt_id"])

    def test_record_fail_attempt(self):
        record = self.manager.record_attempt(
            "HS-PHYS-001", "pass2", 2, "FAIL",
            failure_type="calculation",
            failure_reason="Incorrect result",
        )
        self.assertEqual(record["failure_type"], "calculation")

    def test_record_infrastructure_failure(self):
        self.manager.record_attempt(
            "HS-PHYS-001", "pass3", 1, "FAIL",
            failure_type="infrastructure_failure",
        )
        summary = self.manager.get_summary()
        self.assertEqual(summary["infrastructure_failures"], 1)

    def test_missing_verifier_result(self):
        self.manager.record_attempt(
            "HS-PHYS-001", "pass2", 1, "NO_VERIFIER_RESULT"
        )
        self.assertEqual(
            self.manager.get_summary()["no_verifier_result"], 1
        )

    def test_pass2_and_pass3_stages(self):
        self.manager.record_attempt(
            "HS-PHYS-001", "pass2", 1, "PASS"
        )
        self.manager.record_attempt(
            "HS-PHYS-001", "pass3", 1, "FAIL"
        )
        summary = self.manager.get_summary()
        self.assertEqual(summary["pass2_attempts"], 1)
        self.assertEqual(summary["pass3_attempts"], 1)

    def test_get_attempts_by_stage(self):
        self.manager.record_attempt(
            "HS-PHYS-001", "pass2", 1, "PASS"
        )
        self.manager.record_attempt(
            "HS-PHYS-001", "pass3", 1, "PASS"
        )
        self.assertEqual(len(self.manager.get_attempts("pass2")), 1)

    def test_invalid_stage_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.record_attempt(
                "HS-PHYS-001", "pass1", 1, "PASS"
            )

    def test_invalid_status_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.record_attempt(
                "HS-PHYS-001", "pass2", 1, "UNKNOWN"
            )

    def test_invalid_attempt_number_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.record_attempt(
                "HS-PHYS-001", "pass2", 0, "PASS"
            )

    def test_invalid_score_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.record_attempt(
                "HS-PHYS-001", "pass2", 1, "PASS",
                score=150,
            )

    def test_json_export(self):
        self.manager.record_attempt(
            "HS-PHYS-001", "pass2", 1, "PASS"
        )
        output = self.manager.export_json()
        self.assertTrue(output.exists())

        data = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(data["summary"]["solved_attempts"], 1)
        self.assertEqual(len(data["attempts"]), 1)

    def test_summary_separates_failure_categories(self):
        self.manager.record_attempt(
            "HS-PHYS-001", "pass2", 1, "PASS"
        )
        self.manager.record_attempt(
            "HS-PHYS-001", "pass2", 2, "FAIL",
            failure_type="syntax",
        )
        self.manager.record_attempt(
            "HS-PHYS-001", "pass3", 1, "FAIL",
            failure_type="infrastructure_failure",
        )
        self.manager.record_attempt(
            "HS-PHYS-001", "pass3", 2, "NO_VERIFIER_RESULT"
        )

        summary = self.manager.get_summary()
        self.assertEqual(summary["solved_attempts"], 1)
        self.assertEqual(summary["scored_non_infrastructure_failures"], 1)
        self.assertEqual(summary["infrastructure_failures"], 1)
        self.assertEqual(summary["no_verifier_result"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
