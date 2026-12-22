
"""Deep review engine for the Handshake Task Assistant Phase 2."""

from datetime import datetime, timezone
import json
from pathlib import Path

from .failure_analyzer import analyze_attempt


class DeepReviewEngine:
    """Reviews the first-stage attempts before fresh Pass@3 attempts."""

    def __init__(self):
        self.review = None

    def review_attempts(self, attempts):
        """Review exactly two Pass@2 attempts and record findings."""

        if not isinstance(attempts, list):
            raise TypeError("attempts must be a list.")

        if len(attempts) != 2:
            raise ValueError("Deep review requires exactly 2 attempts.")

        findings = []
        recommendations = []

        for index, attempt in enumerate(attempts, start=1):
            if not isinstance(attempt, dict):
                raise TypeError("Each attempt must be a dictionary.")

            if attempt.get("stage") != "pass2":
                raise ValueError("Deep review accepts only pass2 attempts.")

            analysis = analyze_attempt(attempt)

            finding = {
                "attempt_number": index,
                "attempt_id": attempt.get("attempt_id"),
                "status": attempt.get("status"),
                "failure_type": analysis.get("failure_type"),
                "failure_reason": analysis.get("reason"),
            }

            findings.append(finding)

            if attempt.get("status") == "FAIL":
                recommendations.append({
                    "attempt_number": index,
                    "failure_type": analysis.get("failure_type"),
                    "recommendation": self._recommend(
                        analysis.get("failure_type")
                    ),
                })

            elif attempt.get("status") == "NO_VERIFIER_RESULT":
                recommendations.append({
                    "attempt_number": index,
                    "failure_type": "missing_verifier_result",
                    "recommendation": (
                        "Check verifier execution and obtain a valid result."
                    ),
                })

        self.review = {
            "review_id": f"DR-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}",
            "stage": "pass2_deep_review",
            "deep_review_completed": True,
            "attempts_reviewed": len(attempts),
            "findings": findings,
            "recommendations": recommendations,
            "reviewed_at": datetime.now(timezone.utc).isoformat(),
        }

        return self.review

    @staticmethod
    def _recommend(failure_type):
        """Provide a targeted review recommendation."""

        recommendations = {
            "syntax": "Inspect syntax errors and rerun syntax validation.",
            "calculation": "Recheck formulas, arithmetic and numerical results.",
            "scientific_logic": (
                "Review scientific assumptions, equations and reasoning."
            ),
            "unit_mismatch": (
                "Check SI units and dimensional consistency."
            ),
            "test_failure": "Inspect failed tests and correct the implementation.",
            "timeout": "Review execution time and timeout conditions.",
            "infrastructure_failure": (
                "Investigate the execution environment before scoring."
            ),
            "missing_verifier_result": (
                "Check verifier execution and obtain a valid result."
            ),
            "other": "Perform a manual review of the failure.",
        }

        return recommendations.get(
            failure_type,
            "Perform a manual review of the failure."
        )

    def get_review(self):
        """Return the most recent review."""

        if self.review is None:
            raise RuntimeError("No deep review has been completed.")

        return self.review

    def export_json(self, filename="deep_review_report.json"):
        """Export the review report as JSON."""

        review = self.get_review()
        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(review, file, indent=4, ensure_ascii=False)

        return str(path)
