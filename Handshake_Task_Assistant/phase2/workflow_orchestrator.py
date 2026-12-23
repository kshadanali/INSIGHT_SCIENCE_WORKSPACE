
"""Workflow orchestrator for Handshake Task Assistant Phase 2."""

from pathlib import Path

from .attempt_manager import AttemptManager
from .attempt_executor import AttemptExecutor
from .attempt_verifier import verify_execution
from .benchmark_engine import BenchmarkEngine
from .deep_review_engine import DeepReviewEngine
from .report_manager import ReportManager


class WorkflowOrchestrator:
    """Integrate execution, verification and staged Pass@5 evaluation."""

    def __init__(
        self,
        output_dir="Handshake_Task_Assistant/outputs/phase2",
        timeout_seconds=10,
    ):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.attempt_manager = AttemptManager(self.output_dir)
        self.attempt_executor = AttemptExecutor(
            timeout_seconds=timeout_seconds
        )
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

    def _execute_attempts(self, code_attempts):
        if not isinstance(code_attempts, list):
            raise TypeError("code_attempts must be a list.")

        results = []

        for attempt in code_attempts:
            if not isinstance(attempt, dict):
                raise TypeError("Each code attempt must be a dictionary.")

            if "source_code" not in attempt:
                raise ValueError("Each attempt requires source_code.")

            if not isinstance(attempt["source_code"], str):
                raise TypeError("source_code must be a string.")

            expected_output = attempt.get("expected_output")

            execution = self.attempt_executor.execute(
                attempt["source_code"]
            )

            verification = verify_execution(
                execution,
                expected_output=expected_output,
            )

            results.append({
                **verification,
                "execution": execution,
            })

        return results

    def _finalize_workflow(self, task_id, deep_review):
        """Benchmark recorded attempts and export reports."""

        all_attempts = self.attempt_manager.get_attempts()

        benchmark_result = self.benchmark_engine.evaluate_pass5(
            attempts=all_attempts,
            deep_review_completed=deep_review["deep_review_completed"],
        )

        report = self.report_manager.create_report(
            task_id=task_id,
            benchmark_result=benchmark_result,
            attempts=all_attempts,
            deep_review=deep_review,
        )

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

    def _complete_workflow(self, task_id, pass2_attempts, pass3_attempts):
        """Record prepared attempts, review Pass@2, then record Pass@3."""

        self._record_stage(task_id, pass2_attempts, "pass2")

        pass2_records = self.attempt_manager.get_attempts(
            stage="pass2"
        )

        deep_review = self.deep_review_engine.review_attempts(
            pass2_records
        )

        self._record_stage(task_id, pass3_attempts, "pass3")

        return self._finalize_workflow(task_id, deep_review)

    def run_pass5_from_code(self, task_id, pass2_code, pass3_code):
        """Execute Pass@2, deep review, then execute fresh Pass@3."""

        if self.workflow_completed:
            raise RuntimeError("Workflow already completed.")

        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("task_id must be a non-empty string.")

        if not isinstance(pass2_code, list) or len(pass2_code) != 2:
            raise ValueError("Pass@2 requires exactly two code attempts.")

        if not isinstance(pass3_code, list) or len(pass3_code) != 3:
            raise ValueError("Pass@3 requires exactly three code attempts.")

        # Stage 1: Execute and record the first two attempts.
        pass2_results = self._execute_attempts(pass2_code)

        self._record_stage(task_id, pass2_results, "pass2")

        # Stage 2: Deep review happens before fresh Pass@3 execution.
        pass2_records = self.attempt_manager.get_attempts(
            stage="pass2"
        )

        deep_review = self.deep_review_engine.review_attempts(
            pass2_records
        )

        # Stage 3: Execute and record three fresh attempts.
        pass3_results = self._execute_attempts(pass3_code)

        self._record_stage(task_id, pass3_results, "pass3")

        # Stage 4: Combined Pass@5 benchmark and report.
        return self._finalize_workflow(task_id, deep_review)

    def run_pass5(self, task_id, pass2_attempts, pass3_attempts):
        """Run Pass@5 using already prepared attempt results."""

        if self.workflow_completed:
            raise RuntimeError("Workflow already completed.")

        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("task_id must be a non-empty string.")

        self._validate_attempts(pass2_attempts, 2, "Pass@2")
        self._validate_attempts(pass3_attempts, 3, "Pass@3")

        return self._complete_workflow(
            task_id,
            pass2_attempts,
            pass3_attempts,
        )
