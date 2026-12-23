"""Tests for the Phase 2 attempt verifier."""

import unittest

from Handshake_Task_Assistant.phase2.attempt_verifier import verify_execution


class TestAttemptVerifier(unittest.TestCase):

    def test_matching_output_passes(self):
        result = verify_execution(
            {"execution_status": "EXECUTED", "stdout": "42\n"},
            expected_output="42",
        )
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["verifier_result"])
        self.assertEqual(result["score"], 1.0)

    def test_mismatched_output_fails(self):
        result = verify_execution(
            {"execution_status": "EXECUTED", "stdout": "40"},
            expected_output="42",
        )
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["failure_type"], "calculation")
        self.assertEqual(result["score"], 0.0)

    def test_missing_expected_output(self):
        result = verify_execution(
            {"execution_status": "EXECUTED", "stdout": "42"}
        )
        self.assertEqual(result["status"], "NO_VERIFIER_RESULT")
        self.assertEqual(result["failure_type"], "missing_verifier_result")

    def test_timeout(self):
        result = verify_execution(
            {"execution_status": "TIMEOUT", "stdout": ""}
        )
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["failure_type"], "timeout")

    def test_infrastructure_error(self):
        result = verify_execution({
            "execution_status": "INFRASTRUCTURE_ERROR",
            "stderr": "Process could not start",
        })
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["failure_type"], "infrastructure_failure")

    def test_syntax_error(self):
        result = verify_execution({
            "execution_status": "ERROR",
            "stderr": "SyntaxError: invalid syntax",
        })
        self.assertEqual(result["failure_type"], "syntax")

    def test_runtime_error(self):
        result = verify_execution({
            "execution_status": "ERROR",
            "stderr": "ZeroDivisionError",
        })
        self.assertEqual(result["failure_type"], "test_failure")

    def test_unknown_execution_status(self):
        result = verify_execution({"execution_status": "UNKNOWN"})
        self.assertEqual(result["status"], "NO_VERIFIER_RESULT")
        self.assertEqual(result["failure_type"], "missing_verifier_result")

    def test_invalid_execution_result_type(self):
        with self.assertRaises(TypeError):
            verify_execution("invalid")

    def test_invalid_expected_output_type(self):
        with self.assertRaises(TypeError):
            verify_execution(
                {"execution_status": "EXECUTED", "stdout": "42"},
                expected_output=42,
            )

    def test_result_contains_expected_and_actual(self):
        result = verify_execution(
            {"execution_status": "EXECUTED", "stdout": "42"},
            expected_output="42",
        )
        self.assertEqual(result["expected"], "42")
        self.assertEqual(result["actual"], "42")

    def test_whitespace_is_ignored(self):
        result = verify_execution(
            {"execution_status": "EXECUTED", "stdout": " 42\n"},
            expected_output="42",
        )
        self.assertEqual(result["status"], "PASS")


if __name__ == "__main__":
    unittest.main()