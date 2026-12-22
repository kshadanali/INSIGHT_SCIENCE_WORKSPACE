
"""Report management for Handshake Task Assistant Phase 2."""

import json
from datetime import datetime, timezone
from pathlib import Path


class ReportManager:
    """Stores, exports and tracks benchmark reports."""

    def __init__(self):
        self.history = []

    def create_report(
        self,
        task_id,
        benchmark_result,
        attempts,
        deep_review=None,
    ):
        """Create a consolidated report for one benchmark run."""

        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("task_id must be a non-empty string.")

        if not isinstance(benchmark_result, dict):
            raise TypeError("benchmark_result must be a dictionary.")

        if not isinstance(attempts, list):
            raise TypeError("attempts must be a list.")

        if deep_review is not None and not isinstance(deep_review, dict):
            raise TypeError("deep_review must be a dictionary or None.")

        report = {
            "report_id": (
                f"RPT-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}"
            ),
            "task_id": task_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "benchmark_result": benchmark_result,
            "attempt_count": len(attempts),
            "attempts": attempts,
            "deep_review": deep_review,
        }

        self.history.append(report)
        return report

    def get_history(self, task_id=None):
        """Return all reports or reports for a specific task."""

        if task_id is None:
            return list(self.history)

        return [
            report
            for report in self.history
            if report["task_id"] == task_id
        ]

    def get_report(self, report_id):
        """Find a report by its report ID."""

        for report in self.history:
            if report["report_id"] == report_id:
                return report

        raise KeyError(f"Report not found: {report_id}")

    def export_report(self, report_id, filename=None):
        """Export one report as JSON."""

        report = self.get_report(report_id)

        if filename is None:
            filename = f"{report_id}.json"

        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4, ensure_ascii=False)

        return str(path)

    def export_history(self, filename="benchmark_history.json"):
        """Export complete benchmark history."""

        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(self.history, file, indent=4, ensure_ascii=False)

        return str(path)

    def get_summary(self):
        """Return basic benchmark history statistics."""

        total_reports = len(self.history)
        task_ids = sorted({
            report["task_id"] for report in self.history
        })

        return {
            "total_reports": total_reports,
            "unique_tasks": len(task_ids),
            "task_ids": task_ids,
        }
