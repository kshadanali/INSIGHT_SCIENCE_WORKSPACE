
"""Unit tests for Phase 2 Pass@K Benchmark Engine."""

import unittest

from Handshake_Task_Assistant.phase2.benchmark_engine import BenchmarkEngine


class TestBenchmarkEngine(unittest.TestCase):

    def setUp(self):
        self.engine = BenchmarkEngine()

    @staticmethod
    def make_attempt(status, stage="pass2", failure_type=None):
        return {
            "status": status,
            "stage": stage,
            "failure_type": failure_type,
            "failure_reason": "Test failure" if status == "FAIL" else "",
        }

    def test_pass1_success(self):
        attempts = [self.make_attempt("PASS")]
        result = self.engine.evaluate_pass_k(attempts, 1)
        self.assertTrue(result["passed"])
        self.assertEqual(result["solved_attempts"], 1)

    def test_pass1_failure(self):
        attempts = [
            self.make_attempt("FAIL", failure_type="syntax")
        ]
        result = self.engine.evaluate_pass_k(attempts, 1)
        self.assertFalse(result["passed"])

    def test_pass2_success(self):
        attempts = [
            self.make_attempt("FAIL"),
            self.make_attempt("PASS"),
        ]
        result = self.engine.evaluate_pass_k(attempts, 2)
        self.assertTrue(result["passed"])
        self.assertEqual(result["total_attempts"], 2)

    def test_pass2_both_fail(self):
        attempts = [
            self.make_attempt("FAIL"),
            self.make_attempt("FAIL"),
        ]
        result = self.engine.evaluate_pass_k(attempts, 2)
        self.assertFalse(result["passed"])

    def test_pass5_2_plus_3_structure(self):
        attempts = [
            self.make_attempt("FAIL", "pass2", "syntax"),
            self.make_attempt("FAIL", "pass2", "calculation"),
            self.make_attempt("FAIL", "pass3", "test_failure"),
            self.make_attempt("FAIL", "pass3", "scientific_logic"),
            self.make_attempt("FAIL", "pass3", "unit_mismatch"),
        ]

        result = self.engine.evaluate_pass5(
            attempts, deep_review_completed=True
        )

        self.assertEqual(result["combined"]["total_attempts"], 5)
        self.assertEqual(result["first_stage"]["total_attempts"], 2)
        self.assertEqual(result["second_stage"]["total_attempts"], 3)

    def test_pass5_difficulty_gate_passes(self):
        attempts = [
            self.make_attempt("PASS", "pass2"),
            self.make_attempt("FAIL", "pass2", "syntax"),
            self.make_attempt("FAIL", "pass3", "calculation"),
            self.make_attempt("FAIL", "pass3", "test_failure"),
            self.make_attempt("FAIL", "pass3", "unit_mismatch"),
        ]

        result = self.engine.evaluate_pass5(
            attempts, deep_review_completed=True
        )

        self.assertTrue(result["difficulty_gate"]["passed"])

    def test_pass5_gate_fails_too_many_solved(self):
        attempts = [
            self.make_attempt("PASS", "pass2"),
            self.make_attempt("PASS", "pass2"),
            self.make_attempt("PASS", "pass3"),
            self.make_attempt("FAIL", "pass3", "syntax"),
            self.make_attempt("FAIL", "pass3", "calculation"),
        ]

        result = self.engine.evaluate_pass5(
            attempts, deep_review_completed=True
        )

        self.assertFalse(result["difficulty_gate"]["passed"])

    def test_infrastructure_excluded_from_scored_failures(self):
        attempts = [
            self.make_attempt("FAIL", "pass2", "infrastructure_failure"),
            self.make_attempt("FAIL", "pass2", "syntax"),
            self.make_attempt("FAIL", "pass3", "calculation"),
            self.make_attempt("FAIL", "pass3", "test_failure"),
            self.make_attempt("FAIL", "pass3", "unit_mismatch"),
        ]

        result = self.engine.evaluate_pass5(
            attempts, deep_review_completed=True
        )

        self.assertEqual(
            result["combined"]["infrastructure_failures"], 1
        )
        self.assertEqual(
            result["combined"]["non_infrastructure_failures"], 4
        )

    def test_missing_results_separated(self):
        attempts = [
            self.make_attempt("NO_VERIFIER_RESULT", "pass2"),
            self.make_attempt("FAIL", "pass2", "syntax"),
            self.make_attempt("FAIL", "pass3", "calculation"),
            self.make_attempt("FAIL", "pass3", "test_failure"),
            self.make_attempt("FAIL", "pass3", "unit_mismatch"),
        ]

        result = self.engine.evaluate_pass5(
            attempts, deep_review_completed=True
        )

        self.assertEqual(result["combined"]["no_verifier_result"], 1)
        self.assertEqual(
            result["combined"]["non_infrastructure_failures"], 4
        )

    def test_pass5_wrong_attempt_count(self):
        attempts = [
            self.make_attempt("FAIL", "pass2"),
            self.make_attempt("FAIL", "pass2"),
        ]

        with self.assertRaises(ValueError):
            self.engine.evaluate_pass5(attempts, True)

    def test_pass5_wrong_stage_distribution(self):
        attempts = [
            self.make_attempt("FAIL", "pass2"),
            self.make_attempt("FAIL", "pass2"),
            self.make_attempt("FAIL", "pass2"),
            self.make_attempt("FAIL", "pass3"),
            self.make_attempt("FAIL", "pass3"),
        ]

        with self.assertRaises(ValueError):
            self.engine.evaluate_pass5(attempts, True)

    def test_unsupported_pass_k(self):
        with self.assertRaises(ValueError):
            self.engine.evaluate_pass_k([], 3)

    def test_pass5_deep_review_status(self):
        attempts = [
            self.make_attempt("FAIL", "pass2"),
            self.make_attempt("FAIL", "pass2"),
            self.make_attempt("FAIL", "pass3"),
            self.make_attempt("FAIL", "pass3"),
            self.make_attempt("FAIL", "pass3"),
        ]

        result = self.engine.evaluate_pass5(
            attempts, deep_review_completed=False
        )

        self.assertFalse(result["deep_review_completed"])
        self.assertFalse(
            result["first_stage"]["deep_review_completed"]
        )

    def test_invalid_attempt_status(self):
        attempts = [
            self.make_attempt("UNKNOWN")
        ]

        with self.assertRaises(ValueError):
            self.engine.evaluate_pass_k(attempts, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
