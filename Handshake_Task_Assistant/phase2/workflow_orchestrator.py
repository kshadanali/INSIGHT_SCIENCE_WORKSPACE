"""Workflow orchestrator for Handshake Task Assistant Phase 2."""

from pathlib import Path

from .attempt_manager import AttemptManager
from .benchmark_engine import BenchmarkEngine
from .deep_review_engine import DeepReviewEngine
from .report_manager import ReportManager


class WorkflowOrchestrator:
    """Integrate Pass@2, deep review and fresh Pass@3 evaluation."""

    def __init__(self, output_dir="Handshake_Task_Assistant/outputs/phase2"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.attempt_manager = AttemptManager(self.output_dir)
        self.benchmark_engine = BenchmarkEngine()
        self.deep_review_engine = DeepReviewEngine()
        self.report_manager = ReportManager()

        self.workflow_completed = False

    @staticmethod
    def _validate_attempts(attempts, expected_count, stage):
        if not isinstance(attempts, list):
            raise TypeError(f"{stage} attempts must be a list.")

        if len(attempts) != expected_count:
            raise ValueError(
                f"{stage} requires exactly {expected_count} attempts."
            )

        for attempt in attempts:
            if not isinstance(attempt, dict):
                raise TypeError("Each attempt must be a dictionary.")

            if attempt.get("status") not in {
                "PASS", "FAIL", "NO_VERIFIER_RESULT"
            }:
                raise ValueError("Invalid attempt status.")

    def _record_stage(self, task_id, attempts, stage):
        recorded = []

        for number, attempt in enumerate(attempts, start=1):
            result = self.attempt_manager.record_attempt(
                task_id=task_id,
                stage=stage,
                attempt_number=number,
                status=attempt["status"],
                verifier_result=attempt.get("verifier_result"),
                failure_type=attempt.get("failure_type"),
                failure_reason=attempt.get("failure_reason", ""),
                expected=attempt.get("expected"),
                actual=attempt.get("actual"),
                score=attempt.get("score"),
            )

            recorded.append(result)

        return recorded

    def run_pass5(self, task_id, pass2_attempts, pass3_attempts):
        """Run the complete Pass@5 (2+3) evaluation workflow."""

        if self.workflow_completed:
            raise RuntimeError(
                "This orchestrator has already completed a workflow."
            )

        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("task_id must be a non-empty string.")

        self._validate_attempts(pass2_attempts, 2, "Pass@2")
        self._validate_attempts(pass3_attempts, 3, "Pass@3")

        # Stage 1: Record the first two attempts.
        self._record_stage(task_id, pass2_attempts, "pass2")

        # Stage 2: Deep review of the first two attempts.
        pass2_records = self.attempt_manager.get_attempts(stage="pass2")
        deep_review = self.deep_review_engine.review_attempts(
            pass2_records
        )

        # Stage 3: Record three fresh Pass@3 attempts.
        self._record_stage(task_id, pass3_attempts, "pass3")

        # Stage 4: Evaluate all five attempts together.
        all_attempts = self.attempt_manager.get_attempts()

        benchmark_result = self.benchmark_engine.evaluate_pass5(
            attempts=all_attempts,
            deep_review_completed=deep_review["deep_review_completed"],
        )

        # Stage 5: Create the final report.
        report = self.report_manager.create_report(
            task_id=task_id,
            benchmark_result=benchmark_result,
            attempts=all_attempts,
            deep_review=deep_review,
        )

        # Stage 6: Export workflow artifacts.
        attempt_report_path = self.attempt_manager.export_json(
           "attempt_report.json"
        )

        deep_review_path = self.deep_review_engine.export_json(
            str(self.output_dir / "deep_review_report.json")
        )

        report_id = report.get("report_id")

        if report_id is None:
            raise RuntimeError("Report manager did not return a report ID.")

        final_report_path = self.report_manager.export_report(
            report_id,
            str(self.output_dir / "final_benchmark_report.json"),
        )

        history_path = self.report_manager.export_history(
            str(self.output_dir / "benchmark_history.json")
        )

        self.workflow_completed = True

        return {
            "task_id": task_id,
            "workflow_completed": True,
            "benchmark_result": benchmark_result,
            "deep_review": deep_review,
            "report": report,
            "artifacts": {
                "attempt_report": str(attempt_report_path),
                "deep_review_report": str(deep_review_path),
                "final_report": str(final_report_path),
                "benchmark_history": str(history_path),
            },
        }