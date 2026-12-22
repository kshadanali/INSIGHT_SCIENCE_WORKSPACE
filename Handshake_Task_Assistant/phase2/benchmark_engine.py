
"""Pass@K Benchmark Engine for Handshake Task Assistant Phase 2."""

from __future__ import annotations

from typing import Any


class BenchmarkEngine:
    """Evaluate AI attempts using Pass@K and a two-stage Pass@5 workflow."""

    def __init__(
        self,
        max_solved_attempts: int = 2,
        minimum_scored_failures: int = 3,
    ):
        if max_solved_attempts < 0:
            raise ValueError("max_solved_attempts cannot be negative")

        if minimum_scored_failures < 0:
            raise ValueError("minimum_scored_failures cannot be negative")

        self.max_solved_attempts = max_solved_attempts
        self.minimum_scored_failures = minimum_scored_failures

    @staticmethod
    def _validate_attempts(attempts: list[dict[str, Any]]) -> None:
        if not isinstance(attempts, list):
            raise ValueError("attempts must be a list")

        for attempt in attempts:
            if not isinstance(attempt, dict):
                raise ValueError("Every attempt must be a dictionary")

            if attempt.get("status") not in {
                "PASS", "FAIL", "NO_VERIFIER_RESULT"
            }:
                raise ValueError("Invalid attempt status")

            if attempt.get("stage") not in {"pass2", "pass3"}:
                raise ValueError("Invalid attempt stage")

    @staticmethod
    def _count(attempts: list[dict[str, Any]]) -> dict[str, int]:
        summary = {
            "total_attempts": len(attempts),
            "solved_attempts": 0,
            "non_infrastructure_failures": 0,
            "infrastructure_failures": 0,
            "no_verifier_result": 0,
        }

        for attempt in attempts:
            status = attempt["status"]

            if status == "PASS":
                summary["solved_attempts"] += 1

            elif status == "NO_VERIFIER_RESULT":
                summary["no_verifier_result"] += 1

            elif attempt.get("failure_type") == "infrastructure_failure":
                summary["infrastructure_failures"] += 1

            else:
                summary["non_infrastructure_failures"] += 1

        return summary

    def evaluate_pass_k(
        self,
        attempts: list[dict[str, Any]],
        k: int,
    ) -> dict[str, Any]:
        """Evaluate Pass@1, Pass@2 or Pass@5."""

        if k not in {1, 2, 5}:
            raise ValueError("Supported benchmark values are 1, 2 and 5")

        self._validate_attempts(attempts)

        if len(attempts) != k:
            raise ValueError(f"Pass@{k} requires exactly {k} attempts")

        summary = self._count(attempts)

        return {
            "benchmark": f"Pass@{k}",
            **summary,
            "passed": summary["solved_attempts"] > 0,
            "attempts": attempts,
            "attempt_results": [
                {
                    "attempt_number": index + 1,
                    "status": attempt["status"],
                    "failure_type": attempt.get("failure_type"),
                    "failure_reason": attempt.get("failure_reason", ""),
                }
                for index, attempt in enumerate(attempts)
            ],
        }

    def evaluate_pass5(
        self,
        attempts: list[dict[str, Any]],
        deep_review_completed: bool,
    ) -> dict[str, Any]:
        """Evaluate the two-stage Pass@5 (2+3) workflow."""

        self._validate_attempts(attempts)

        if len(attempts) != 5:
            raise ValueError("Pass@5 requires exactly five attempts")

        pass2_attempts = [
            a for a in attempts if a["stage"] == "pass2"
        ]
        pass3_attempts = [
            a for a in attempts if a["stage"] == "pass3"
        ]

        if len(pass2_attempts) != 2 or len(pass3_attempts) != 3:
            raise ValueError(
                "Pass@5 requires exactly 2 pass2 and 3 pass3 attempts"
            )

        first_stage = self._count(pass2_attempts)
        second_stage = self._count(pass3_attempts)
        combined = self._count(attempts)

        gate_passed = (
            combined["solved_attempts"] <= self.max_solved_attempts
            and combined["non_infrastructure_failures"]
            >= self.minimum_scored_failures
        )

        return {
            "benchmark": "Pass@5 (2+3)",
            "first_stage": {
                "stage": "Pass@2",
                **first_stage,
                "deep_review_completed": bool(deep_review_completed),
            },
            "second_stage": {
                "stage": "Fresh Pass@3",
                **second_stage,
            },
            "combined": combined,
            "deep_review_completed": bool(deep_review_completed),
            "difficulty_gate": {
                "passed": gate_passed,
                "max_solved_attempts": self.max_solved_attempts,
                "minimum_scored_failures": self.minimum_scored_failures,
                "solved_attempt_condition": (
                    combined["solved_attempts"] <= self.max_solved_attempts
                ),
                "failure_condition": (
                    combined["non_infrastructure_failures"]
                    >= self.minimum_scored_failures
                ),
                "infrastructure_failures_excluded": True,
                "missing_results_excluded": True,
            },
            "attempts": attempts,
            "attempt_results": [
                {
                    "attempt_number": index + 1,
                    "stage": attempt["stage"],
                    "status": attempt["status"],
                    "failure_type": attempt.get("failure_type"),
                    "failure_reason": attempt.get("failure_reason", ""),
                }
                for index, attempt in enumerate(attempts)
            ],
        }
