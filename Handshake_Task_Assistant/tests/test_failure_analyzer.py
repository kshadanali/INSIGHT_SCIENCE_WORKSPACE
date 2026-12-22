
"""Unit tests for Phase 2 Failure Analyzer."""

import unittest

from Handshake_Task_Assistant.phase2.failure_analyzer import (
    analyze_attempt,
    classify_failure,
)


class TestFailureAnalyzer(unittest.TestCase):

    def test_syntax_failure(self):
        result = classify_failure("SyntaxError: invalid syntax")
        self.assertEqual(result["failure_type"], "syntax")

    def test_timeout_failure(self):
        result = classify_failure("Execution timed out")
        self.assertEqual(result["failure_type"], "timeout")

    def test_infrastructure_failure(self):
        result = classify_failure("Connection error")
        self.assertEqual(result["failure_type"], "infrastructure_failure")

    def test_unit_mismatch(self):
        result = classify_failure("Unit mismatch detected")
        self.assertEqual(result["failure_type"], "unit_mismatch")

    def test_test_failure(self):
        result = classify_failure("AssertionError: test failed")
        self.assertEqual(result["failure_type"], "test_failure")

    def test_calculation_failure(self):
        result = classify_failure("Incorrect calculation result")
        self.assertEqual(result["failure_type"], "calculation")

    def test_scientific_logic_failure(self):
        result = classify_failure("Scientific logic violation")
        self.assertEqual(result["failure_type"], "scientific_logic")

    def test_missing_verifier_result(self):
        result = classify_failure(
            verifier_result={"result_available": False}
        )
        self.assertEqual(
            result["failure_type"], "missing_verifier_result"
        )

    def test_unknown_failure(self):
        result = classify_failure("Unrecognized issue")
        self.assertEqual(result["failure_type"], "other")
        self.assertTrue(result["manual_review_required"])

    def test_explicit_failure_type(self):
        result = classify_failure(
            "Some error",
            failure_type="calculation",
        )
        self.assertEqual(result["failure_type"], "calculation")
        self.assertEqual(result["confidence"], "explicit")

    def test_invalid_failure_type(self):
        with self.assertRaises(ValueError):
            classify_failure(failure_type="unknown_category")

    def test_pass_attempt(self):
        result = analyze_attempt({"status": "PASS"})
        self.assertIsNone(result["failure_type"])
        self.assertFalse(result["manual_review_required"])

    def test_failed_attempt(self):
        result = analyze_attempt({
            "status": "FAIL",
            "failure_reason": "SyntaxError: invalid syntax",
            "failure_type": None,
        })
        self.assertEqual(result["failure_type"], "syntax")

    def test_missing_result_attempt(self):
        result = analyze_attempt({
            "status": "NO_VERIFIER_RESULT"
        })
        self.assertEqual(
            result["failure_type"], "missing_verifier_result"
        )

    def test_invalid_attempt_status(self):
        with self.assertRaises(ValueError):
            analyze_attempt({"status": "UNKNOWN"})

    def test_invalid_attempt_input(self):
        with self.assertRaises(ValueError):
            analyze_attempt("not a dictionary")


if __name__ == "__main__":
    unittest.main(verbosity=2)
