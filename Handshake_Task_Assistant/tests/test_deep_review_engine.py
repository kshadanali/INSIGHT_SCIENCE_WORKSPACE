
import unittest
import tempfile
from pathlib import Path

from Handshake_Task_Assistant.phase2.deep_review_engine import (
    DeepReviewEngine,
)


def make_attempt(number, status="FAIL", failure_type="calculation"):
    return {
        "attempt_id": f"ATT-{number}",
        "task_id": "HS-PHYS-001",
        "stage": "pass2",
        "attempt_number": number,
        "status": status,
        "verifier_result": status == "PASS",
        "failure_type": failure_type if status == "FAIL" else None,
        "failure_reason": (
            "Test failure reason" if status == "FAIL" else None
        ),
        "expected": "Expected result",
        "actual": "Actual result",
        "score": 0 if status == "FAIL" else 1,
    }


class TestDeepReviewEngine(unittest.TestCase):

    def setUp(self):
        self.engine = DeepReviewEngine()

    def test_reviews_two_attempts(self):
        attempts = [
            make_attempt(1),
            make_attempt(2),
        ]

        result = self.engine.review_attempts(attempts)

        self.assertTrue(result["deep_review_completed"])
        self.assertEqual(result["attempts_reviewed"], 2)
        self.assertEqual(len(result["findings"]), 2)

    def test_review_records_failure_type(self):
        attempts = [
            make_attempt(1, failure_type="calculation"),
            make_attempt(2, failure_type="unit_mismatch"),
        ]

        result = self.engine.review_attempts(attempts)

        self.assertEqual(
            result["findings"][0]["failure_type"],
            "calculation",
        )
        self.assertEqual(
            result["findings"][1]["failure_type"],
            "unit_mismatch",
        )

    def test_pass_attempt_has_no_recommendation(self):
        attempts = [
            make_attempt(1, status="PASS"),
            make_attempt(2),
        ]

        result = self.engine.review_attempts(attempts)

        self.assertEqual(len(result["recommendations"]), 1)

    def test_missing_verifier_result_recommendation(self):
        attempts = [
            make_attempt(1, status="NO_VERIFIER_RESULT"),
            make_attempt(2),
        ]

        result = self.engine.review_attempts(attempts)

        self.assertEqual(len(result["recommendations"]), 2)
        self.assertEqual(
            result["recommendations"][0]["failure_type"],
            "missing_verifier_result",
        )

    def test_rejects_wrong_attempt_count(self):
        with self.assertRaises(ValueError):
            self.engine.review_attempts([make_attempt(1)])

    def test_rejects_wrong_stage(self):
        attempt = make_attempt(1)
        attempt["stage"] = "pass3"

        with self.assertRaises(ValueError):
            self.engine.review_attempts([
                attempt,
                make_attempt(2),
            ])

    def test_rejects_non_dictionary_attempt(self):
        with self.assertRaises(TypeError):
            self.engine.review_attempts([
                make_attempt(1),
                "invalid",
            ])

    def test_rejects_non_list_input(self):
        with self.assertRaises(TypeError):
            self.engine.review_attempts("invalid")

    def test_get_review_before_review_fails(self):
        with self.assertRaises(RuntimeError):
            self.engine.get_review()

    def test_get_review_returns_completed_review(self):
        self.engine.review_attempts([
            make_attempt(1),
            make_attempt(2),
        ])

        result = self.engine.get_review()

        self.assertTrue(result["deep_review_completed"])

    def test_export_json(self):
        self.engine.review_attempts([
            make_attempt(1),
            make_attempt(2),
        ])

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "deep_review_report.json"

            returned_path = self.engine.export_json(str(output))

            self.assertTrue(Path(returned_path).exists())
            self.assertIn(
                '"deep_review_completed": true',
                output.read_text(encoding="utf-8"),
            )

    def test_recommendation_for_scientific_logic(self):
        recommendation = self.engine._recommend("scientific_logic")

        self.assertIn("scientific assumptions", recommendation)

    def test_recommendation_for_unknown_failure(self):
        recommendation = self.engine._recommend("unknown")

        self.assertIn("manual review", recommendation)


if __name__ == "__main__":
    unittest.main()
