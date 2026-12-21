"""Reusable Scientific Research Workflow automation module.

Tracks:
- Project metadata and organized folder structure
- Research tasks (via TaskManager)
- Experiment metadata records
- Input data files (with optional local existence check)
- Analysis results and metrics
- Automated TXT and JSON progress summaries
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Optional

# Ensure sibling module imports work whether run directly or imported as a package
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from task_manager import TaskManager  # noqa: E402


class ResearchWorkflow:
    """End-to-end container for organizing and automating a research project."""

    def __init__(
        self,
        project: dict[str, object],
        tasks: Optional[list[dict[str, object]]] = None,
        experiments: Optional[list[dict[str, object]]] = None,
        input_files: Optional[list[dict[str, object]]] = None,
        analysis_results: Optional[list[dict[str, object]]] = None,
    ) -> None:
        self.project: dict[str, object] = dict(project)
        self.tasks = TaskManager(tasks or [])
        self.experiments: list[dict[str, object]] = list(experiments or [])
        self.input_files: list[dict[str, object]] = list(input_files or [])
        self.analysis_results: list[dict[str, object]] = list(analysis_results or [])

    # ------------------------------------------------------------------
    # Project Creation & JSON Persistence
    # ------------------------------------------------------------------
    @classmethod
    def create_project(
        cls,
        project_id: str,
        title: str,
        domain: str,
        lead: str,
        objective: str,
        created_date: Optional[str] = None,
    ) -> "ResearchWorkflow":
        """Create a brand-new empty research workflow project."""
        date_str = created_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        project_meta: dict[str, object] = {
            "project_id": project_id,
            "title": title,
            "domain": domain,
            "lead": lead,
            "objective": objective,
            "created_date": date_str,
        }
        return cls(project=project_meta)

    @classmethod
    def from_json(cls, json_path: str | Path) -> "ResearchWorkflow":
        """Load a research workflow project from a JSON file."""
        path = Path(json_path)
        if not path.exists():
            raise FileNotFoundError(f"Project JSON file not found: {path}")
        payload = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            project=payload["project"],
            tasks=payload.get("tasks", []),
            experiments=payload.get("experiments", []),
            input_files=payload.get("input_files", []),
            analysis_results=payload.get("analysis_results", []),
        )

    def to_dict(self) -> dict[str, object]:
        """Serialize the complete workflow state into a JSON-ready dictionary."""
        return {
            "project": self.project,
            "tasks": self.tasks.to_list(),
            "experiments": self.experiments,
            "input_files": self.input_files,
            "analysis_results": self.analysis_results,
        }

    def save_json(self, output_path: str | Path) -> Path:
        """Save the full workflow state to a formatted JSON file."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return path

    # ------------------------------------------------------------------
    # Project Folder Organization
    # ------------------------------------------------------------------
    def setup_project_structure(self, base_dir: str | Path) -> dict[str, Path]:
        """Create organized project folders without deleting or overwriting files."""
        project_id = str(self.project["project_id"])
        root = Path(base_dir) / project_id
        subfolders = {
            "root": root,
            "raw_data": root / "raw_data",
            "experiments": root / "experiments",
            "analysis": root / "analysis",
            "reports": root / "reports",
        }
        for folder in subfolders.values():
            folder.mkdir(parents=True, exist_ok=True)
        return subfolders

    # ------------------------------------------------------------------
    # Experiment, Input File, and Analysis Result Tracking
    # ------------------------------------------------------------------
    def record_experiment(
        self,
        exp_id: str,
        title: str,
        parameters: dict[str, object],
        notes: str = "",
        status: str = "Completed",
        date: Optional[str] = None,
    ) -> dict[str, object]:
        """Record metadata for a scientific experiment run."""
        entry: dict[str, object] = {
            "exp_id": exp_id,
            "title": title,
            "date": date or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "status": status,
            "parameters": parameters,
            "notes": notes,
        }
        self.experiments.append(entry)
        return entry

    def register_input_file(
        self,
        file_id: str,
        relative_path: str,
        file_format: str,
        description: str,
        source: str = "Synthetic",
    ) -> dict[str, object]:
        """Register an input dataset used by the research project."""
        entry: dict[str, object] = {
            "file_id": file_id,
            "path": relative_path,
            "format": file_format,
            "description": description,
            "source": source,
        }
        self.input_files.append(entry)
        return entry

    def record_analysis_result(
        self,
        result_id: str,
        title: str,
        method: str,
        metrics: dict[str, object],
        summary: str,
        output_file: str = "",
    ) -> dict[str, object]:
        """Record a completed analysis result along with key quantitative metrics."""
        entry: dict[str, object] = {
            "result_id": result_id,
            "title": title,
            "method": method,
            "metrics": metrics,
            "summary": summary,
            "output_file": output_file,
        }
        self.analysis_results.append(entry)
        return entry

    # ------------------------------------------------------------------
    # Automated Progress Summaries (JSON & TXT)
    # ------------------------------------------------------------------
    def build_summary_dict(self, workspace_root: Optional[Path] = None) -> dict[str, object]:
        """Build a structured JSON-ready summary of project progress and records."""
        task_progress = self.tasks.get_progress_summary()

        # Check whether registered input files exist relative to workspace_root
        checked_inputs = []
        for item in self.input_files:
            item_copy = dict(item)
            if workspace_root is not None:
                candidate = workspace_root / str(item["path"])
                item_copy["exists_in_workspace"] = candidate.exists()
            checked_inputs.append(item_copy)

        return {
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "project": self.project,
            "progress": {
                **task_progress,
                "experiments_recorded": len(self.experiments),
                "input_files_tracked": len(self.input_files),
                "analysis_results_recorded": len(self.analysis_results),
            },
            "tasks_by_status": {
                "Completed": [t["title"] for t in self.tasks.list_tasks("Completed")],
                "In Progress": [t["title"] for t in self.tasks.list_tasks("In Progress")],
                "Pending": [t["title"] for t in self.tasks.list_tasks("Pending")],
            },
            "experiments": self.experiments,
            "input_files": checked_inputs,
            "analysis_results": self.analysis_results,
        }

    def build_summary_text(self, workspace_root: Optional[Path] = None) -> str:
        """Render a clean, human-readable TXT workflow summary."""
        data = self.build_summary_dict(workspace_root=workspace_root)
        proj = data["project"]
        prog = data["progress"]

        lines = [
            "================================================================",
            "SCIENTIFIC RESEARCH WORKFLOW SUMMARY",
            "================================================================",
            f"Project ID        : {proj['project_id']}",
            f"Title             : {proj['title']}",
            f"Domain            : {proj['domain']}",
            f"Lead Researcher   : {proj['lead']}",
            f"Created Date      : {proj['created_date']}",
            f"Generated At      : {data['generated_at_utc']}",
            f"Objective         : {proj['objective']}",
            "",
            "1. RESEARCH PROGRESS OVERVIEW",
            f"   Total tasks       : {prog['total_tasks']}",
            f"   Completed         : {prog['completed']}",
            f"   In Progress       : {prog['in_progress']}",
            f"   Pending           : {prog['pending']}",
            f"   Completion rate   : {prog['completion_pct']}%",
            f"   Experiments logged: {prog['experiments_recorded']}",
            f"   Input files       : {prog['input_files_tracked']}",
            f"   Analysis results  : {prog['analysis_results_recorded']}",
            "",
            "2. TASK BREAKDOWN",
        ]

        for status_label in ("Completed", "In Progress", "Pending"):
            items = data["tasks_by_status"][status_label]
            lines.append(f"   [{status_label}] ({len(items)})")
            if items:
                for title in items:
                    lines.append(f"     - {title}")
            else:
                lines.append("     - (none)")

        lines.extend(["", "3. EXPERIMENT METADATA"])
        for exp in data["experiments"]:
            lines.append(
                f"   - {exp['exp_id']} ({exp['date']}, {exp['status']}): {exp['title']}"
            )
            lines.append(f"     Parameters: {exp['parameters']}")
            if exp.get("notes"):
                lines.append(f"     Notes     : {exp['notes']}")

        lines.extend(["", "4. TRACKED INPUT DATA FILES"])
        for f in data["input_files"]:
            exists_note = ""
            if "exists_in_workspace" in f:
                exists_note = " [FOUND]" if f["exists_in_workspace"] else " [NOT FOUND]"
            lines.append(
                f"   - {f['file_id']} ({f['format']}, {f['source']}): {f['path']}{exists_note}"
            )
            lines.append(f"     Description: {f['description']}")

        lines.extend(["", "5. ANALYSIS RESULTS"])
        for res in data["analysis_results"]:
            lines.append(f"   - {res['result_id']}: {res['title']} ({res['method']})")
            lines.append(f"     Metrics: {res['metrics']}")
            lines.append(f"     Summary: {res['summary']}")
            if res.get("output_file"):
                lines.append(f"     Output : {res['output_file']}")

        lines.append("================================================================")
        return "\n".join(lines) + "\n"

    def export_summaries(
        self, output_dir: str | Path, workspace_root: Optional[Path] = None
    ) -> tuple[Path, Path]:
        """Write workflow summary in both TXT and JSON formats."""
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)

        txt_path = out / "workflow_summary.txt"
        json_path = out / "workflow_summary.json"

        txt_path.write_text(
            self.build_summary_text(workspace_root=workspace_root), encoding="utf-8"
        )
        json_path.write_text(
            json.dumps(self.build_summary_dict(workspace_root=workspace_root), indent=2),
            encoding="utf-8",
        )
        return txt_path, json_path


def main() -> None:
    """Quick standalone demonstration of ResearchWorkflow creation."""
    wf = ResearchWorkflow.create_project(
        project_id="DEMO-001",
        title="Quick Workflow Self-Check",
        domain="Multidisciplinary Science",
        lead="Research Team",
        objective="Verify ResearchWorkflow class creation and summary rendering.",
    )
    wf.tasks.add_task("T-1", "Initialize workflow", owner="Lead", status="Completed")
    wf.record_experiment("E-1", "Baseline Check", {"temp_c": 25.0}, notes="Synthetic test")
    wf.record_analysis_result(
        "R-1", "Self-Check Result", "Verification", {"passed": True}, "All checks OK."
    )
    print(wf.build_summary_text())


if __name__ == "__main__":
    main()
