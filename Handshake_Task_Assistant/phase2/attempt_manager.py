
"""Attempt Manager for Handshake Task Assistant Phase 2.

Records multiple AI attempts and their individual verifier outcomes.
Supports Pass@2 and Pass@3 stages and persistent JSON reports.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


VALID_STAGES = {"pass2", "pass3"}
VALID_STATUSES = {"PASS", "FAIL", "NO_VERIFIER_RESULT"}
VALID_FAILURE_TYPES = {
    "syntax",
    "calculation",
    "scientific_logic",
    "unit_mismatch",
    "test_failure",
    "timeout",
    "infrastructure_failure",
    "missing_verifier_result",
    "other",
}


class AttemptManager:
    """Store, validate and export AI attempt records."""

    def __init__(self, output_dir: str | Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.attempts: list[dict] = []

    def record_attempt(
        self,
        task_id: str,
        stage: str,
        attempt_number: int,
        status: str,
        verifier_result: dict | None = None,
        failure_type: str | None = None,
        failure_reason: str = "",
        expected: object = None,
        actual: object = None,
        score: float | None = None,
    ) -> dict:
        """Record one AI attempt and its verifier outcome."""

        if not task_id.strip():
            raise ValueError("task_id cannot be empty")

        if stage not in VALID_STAGES:
            raise ValueError(f"Invalid stage: {stage}")

        if not isinstance(attempt_number, int) or isinstance(attempt_number, bool) or attempt_number < 1:
            raise ValueError("attempt_number must be a positive integer")

        if status not in VALID_STATUSES:
            raise ValueError(f"Invalid status: {status}")

        if status == "NO_VERIFIER_RESULT":
            failure_type = "missing_verifier_result"
        elif status == "FAIL" and failure_type is None:
            failure_type = "other"

        if failure_type is not None and failure_type not in VALID_FAILURE_TYPES:
            raise ValueError(f"Invalid failure type: {failure_type}")

        if status == "PASS" and failure_type is not None:
            raise ValueError("Passing attempts cannot have a failure type")

        if score is not None and (
            not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not 0 <= score <= 100
        ):
            raise ValueError("score must be between 0 and 100")

        record = {
            "attempt_id": str(uuid4()),
            "task_id": task_id,
            "stage": stage,
            "attempt_number": attempt_number,
            "status": status,
            "verifier_result": verifier_result,
            "failure_type": failure_type,
            "failure_reason": failure_reason,
            "expected": expected,
            "actual": actual,
            "score": score,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        self.attempts.append(record)
        return record

    def get_attempts(self, stage: str | None = None) -> list[dict]:
        """Return all attempts, optionally filtered by stage."""
        if stage is not None and stage not in VALID_STAGES:
            raise ValueError(f"Invalid stage: {stage}")

        return [
            attempt.copy()
            for attempt in self.attempts
            if stage is None or attempt["stage"] == stage
        ]

    def get_summary(self) -> dict:
        """Summarize attempts without treating missing results as failures."""

        summary = {
            "total_attempts": len(self.attempts),
            "solved_attempts": 0,
            "scored_non_infrastructure_failures": 0,
            "infrastructure_failures": 0,
            "no_verifier_result": 0,
            "pass2_attempts": 0,
            "pass3_attempts": 0,
        }

        for attempt in self.attempts:
            status = attempt["status"]

            if status == "PASS":
                summary["solved_attempts"] += 1
            elif status == "NO_VERIFIER_RESULT":
                summary["no_verifier_result"] += 1
            elif attempt["failure_type"] == "infrastructure_failure":
                summary["infrastructure_failures"] += 1
            else:
                summary["scored_non_infrastructure_failures"] += 1

            if attempt["stage"] == "pass2":
                summary["pass2_attempts"] += 1
            else:
                summary["pass3_attempts"] += 1

        return summary

    def export_json(self, filename: str = "attempt_report.json") -> Path:
        """Export attempt records and summary as JSON."""

        if Path(filename).name != filename or not filename.endswith(".json"):
            raise ValueError("filename must be a simple .json filename")

        destination = self.output_dir / filename

        report = {
            "report_type": "handshake_attempt_report",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "summary": self.get_summary(),
            "attempts": self.attempts,
        }

        destination.write_text(
            json.dumps(report, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        return destination
