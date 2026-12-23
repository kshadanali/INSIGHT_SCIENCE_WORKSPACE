
"""Tests for execution-based Pass@5 workflow."""

import tempfile
import unittest

from Handshake_Task_Assistant.phase2.workflow_orchestrator import (
    WorkflowOrchestrator,
)


class TestWorkflowCodeExecution(unittest.TestCase):

    def test_execute_and_verify_five_attempts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            workflow = WorkflowOrchestrator(output_dir=temp_dir)

            pass2_code = [
                {"source_code": "print(42)", "expected_output": "42"},
                {"source_code": "print(10)", "expected_output": "10"},
            ]

            pass3_code = [
                {"source_code": "print(5)", "expected_output": "5"},
                {"source_code": "print(7)", "expected_output": "8"},
                {"source_code": "print(9)", "expected_output": "9"},
            ]

            result = workflow.run_pass5_from_code(
                task_id="TEST-CODE-001",
                pass2_code=pass2_code,
                pass3_code=pass3_code,
            )

            self.assertTrue(result["workflow_completed"])

            attempts = result["benchmark_result"]["attempts"]
            self.assertEqual(len(attempts), 5)

            statuses = [attempt["status"] for attempt in attempts]

            self.assertEqual(
                statuses,
                ["PASS", "PASS", "PASS", "FAIL", "PASS"],
            )

    def test_missing_expected_output_is_not_pass(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            workflow = WorkflowOrchestrator(output_dir=temp_dir)

            results = workflow._execute_attempts([
                {"source_code": "print(42)"}
            ])

            self.assertEqual(
                results[0]["status"],
                "NO_VERIFIER_RESULT",
            )

    def test_execution_error_is_recorded(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            workflow = WorkflowOrchestrator(output_dir=temp_dir)

            results = workflow._execute_attempts([
                {"source_code": "print(1 / 0)", "expected_output": "0"}
            ])

            self.assertEqual(results[0]["status"], "FAIL")

    def test_invalid_code_attempt_count(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            workflow = WorkflowOrchestrator(output_dir=temp_dir)

            with self.assertRaises(ValueError):
                workflow.run_pass5_from_code(
                    task_id="TEST-CODE-002",
                    pass2_code=[],
                    pass3_code=[],
                )

    def test_deep_review_runs_between_pass2_and_pass3(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            workflow = WorkflowOrchestrator(output_dir=temp_dir)

            events = []
            original_execute = workflow._execute_attempts
            original_review = (
                workflow.deep_review_engine.review_attempts
            )

            execution_count = 0

            def tracked_execute(code_attempts):
                nonlocal execution_count
                execution_count += 1

                if execution_count == 1:
                    events.append("pass2_execute")
                else:
                    events.append("pass3_execute")

                return original_execute(code_attempts)

            def tracked_review(attempts):
                events.append("deep_review")
                return original_review(attempts)

            workflow._execute_attempts = tracked_execute
            workflow.deep_review_engine.review_attempts = tracked_review

            workflow.run_pass5_from_code(
                task_id="TEST-ORDER-001",
                pass2_code=[
                    {"source_code": "print(1)", "expected_output": "1"},
                    {"source_code": "print(2)", "expected_output": "2"},
                ],
                pass3_code=[
                    {"source_code": "print(3)", "expected_output": "3"},
                    {"source_code": "print(4)", "expected_output": "4"},
                    {"source_code": "print(5)", "expected_output": "5"},
                ],
            )

            self.assertEqual(
                events,
                [
                    "pass2_execute",
                    "deep_review",
                    "pass3_execute",
                ],
            )


if __name__ == "__main__":
    unittest.main()
