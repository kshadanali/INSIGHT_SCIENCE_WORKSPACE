"""Tests for the Phase 2 workflow orchestrator."""

import json
import tempfile
import unittest
from pathlib import Path

from Handshake_Task_Assistant.phase2.workflow_orchestrator import (
    WorkflowOrchestrator,
)


class TestWorkflowOrchestrator(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.output_dir = Path(self.temp_dir.name)

        self.orchestrator = WorkflowOrchestrator(
            output_dir=self.output_dir
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    @staticmethod
    def make_attempt(status, failure_type=None):
        return {
            "status": status,
            "verifier_result": status == "PASS",
            "failure_type": failure_type,
            "failure_reason": (
                "Test failure" if status == "FAIL" else ""
            ),
            "expected": 10,
            "actual": 8 if status == "FAIL" else 10,
            "score": 1.0 if status == "PASS" else 0.0,
        }

    def test_complete_pass5_workflow(self):
        pass2 = [
            self.make_attempt("PASS"),
            self.make_attempt("FAIL", "calculation"),
        ]

        pass3 = [
            self.make_attempt("FAIL", "syntax"),
            self.make_attempt("FAIL", "unit_mismatch"),
            self.make_attempt("PASS"),
        ]

        result = self.orchestrator.run_pass5(
            "TEST-001", pass2, pass3
        )

        self.assertTrue(result["workflow_completed"])
        self.assertEqual(
            len(result["benchmark_result"]["attempts"]), 5
        )
        self.assertTrue(
            result["deep_review"]["deep_review_completed"]
        )

    def test_records_two_pass2_attempts(self):
        self.orchestrator.run_pass5(
            "TEST-002",
            [
                self.make_attempt("PASS"),
                self.make_attempt("FAIL", "calculation"),
            ],
            [
                self.make_attempt("FAIL", "syntax"),
                self.make_attempt("FAIL", "test_failure"),
                self.make_attempt("FAIL", "unit_mismatch"),
            ],
        )

        attempts = self.orchestrator.attempt_manager.get_attempts(
            stage="pass2"
        )

        self.assertEqual(len(attempts), 2)

    def test_records_three_pass3_attempts(self):
        self.orchestrator.run_pass5(
            "TEST-003",
            [
                self.make_attempt("PASS"),
                self.make_attempt("FAIL", "calculation"),
            ],
            [
                self.make_attempt("FAIL", "syntax"),
                self.make_attempt("FAIL", "test_failure"),
                self.make_attempt("FAIL", "unit_mismatch"),
            ],
        )

        attempts = self.orchestrator.attempt_manager.get_attempts(
            stage="pass3"
        )

        self.assertEqual(len(attempts), 3)

    def test_rejects_wrong_pass2_count(self):
        with self.assertRaises(ValueError):
            self.orchestrator.run_pass5(
                "TEST-004",
                [self.make_attempt("PASS")],
                [
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                ],
            )

    def test_rejects_wrong_pass3_count(self):
        with self.assertRaises(ValueError):
            self.orchestrator.run_pass5(
                "TEST-005",
                [
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                ],
                [self.make_attempt("PASS")],
            )

    def test_rejects_invalid_status(self):
        with self.assertRaises(ValueError):
            self.orchestrator.run_pass5(
                "TEST-006",
                [
                    self.make_attempt("INVALID"),
                    self.make_attempt("PASS"),
                ],
                [
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                ],
            )

    def test_rejects_empty_task_id(self):
        with self.assertRaises(ValueError):
            self.orchestrator.run_pass5(
                "",
                [
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                ],
                [
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                ],
            )

    def test_exports_all_artifacts(self):
        result = self.orchestrator.run_pass5(
            "TEST-007",
            [
                self.make_attempt("PASS"),
                self.make_attempt("FAIL", "calculation"),
            ],
            [
                self.make_attempt("FAIL", "syntax"),
                self.make_attempt("FAIL", "test_failure"),
                self.make_attempt("FAIL", "unit_mismatch"),
            ],
        )

        for path in result["artifacts"].values():
            self.assertTrue(Path(path).exists())

    def test_artifacts_contain_valid_json(self):
        result = self.orchestrator.run_pass5(
            "TEST-008",
            [
                self.make_attempt("PASS"),
                self.make_attempt("FAIL", "calculation"),
            ],
            [
                self.make_attempt("FAIL", "syntax"),
                self.make_attempt("FAIL", "test_failure"),
                self.make_attempt("FAIL", "unit_mismatch"),
            ],
        )

        for path in result["artifacts"].values():
            with open(path, encoding="utf-8") as file:
                data = json.load(file)

            self.assertIsInstance(data, (dict, list))

    def test_prevents_second_workflow_run(self):
        self.orchestrator.run_pass5(
            "TEST-009",
            [
                self.make_attempt("PASS"),
                self.make_attempt("FAIL", "calculation"),
            ],
            [
                self.make_attempt("FAIL", "syntax"),
                self.make_attempt("FAIL", "test_failure"),
                self.make_attempt("FAIL", "unit_mismatch"),
            ],
        )

        with self.assertRaises(RuntimeError):
            self.orchestrator.run_pass5(
                "TEST-010",
                [
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                ],
                [
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                    self.make_attempt("PASS"),
                ],
            )


if __name__ == "__main__":
    unittest.main()