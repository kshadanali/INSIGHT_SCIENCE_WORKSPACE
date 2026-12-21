"""Run the end-to-end Research Automation demo workflow.

Steps:
1. Load `sample_research_project.json` (read-only; original file stays untouched).
2. Create an organized project folder structure under `outputs/<project_id>/`.
3. Demonstrate live workflow updates in memory:
   - Transition task T-003 from "In Progress" to "Completed"
   - Record a new experiment metadata entry (EXP-103)
   - Record a new analysis result (RES-02)
4. Export final workflow summaries in BOTH TXT and JSON formats.
5. Save a snapshot of the updated project state to `outputs/<project_id>/reports/`.
"""

from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from research_workflow import ResearchWorkflow  # noqa: E402


def main() -> None:
    sample_json = SCRIPT_DIR / "sample_research_project.json"
    outputs_root = SCRIPT_DIR / "outputs"

    # 1. Load project from JSON (never modifies the source template)
    workflow = ResearchWorkflow.from_json(sample_json)

    # 2. Organize project output subfolders safely
    folders = workflow.setup_project_structure(outputs_root)

    # 3. Perform example workflow updates in memory
    workflow.tasks.update_status(
        "T-003",
        "Completed",
        note="Verified Welch's t-test and OLS regression metrics.",
    )
    workflow.record_experiment(
        exp_id="EXP-103",
        title="Temperature Sensitivity Verification Run",
        parameters={"setpoint_c": 35.0, "method": "Optimized", "replicates": 3},
        notes="Synthetic follow-up verification experiment logged automatically.",
        status="Completed",
        date="2026-12-21",
    )
    workflow.record_analysis_result(
        result_id="RES-02",
        title="Yield vs. Temperature Linear Fit",
        method="Ordinary Least Squares (Statsmodels)",
        metrics={"slope": 0.7713, "intercept": 54.1626, "r_squared": 0.2097, "p_value": 0.0109},
        summary="Positive linear association between temperature and yield (p = 0.0109).",
        output_file="Scientific_Data_Analysis/outputs/cleaned_scientific_analysis.xlsx",
    )

    # 4. Export TXT and JSON workflow summaries + updated project snapshot JSON
    reports_dir = folders["reports"]
    txt_summary, json_summary = workflow.export_summaries(
        output_dir=reports_dir, workspace_root=WORKSPACE_ROOT
    )
    snapshot_json = workflow.save_json(reports_dir / "project_state_snapshot.json")

    # 5. Display final summary and generated paths
    print(txt_summary.read_text(encoding="utf-8"))
    print("=== Organized Project Folders ===")
    for label, path in folders.items():
        print(f"  [{label:<11}] {path}")

    print("\n=== Exported Workflow Files ===")
    for path in (txt_summary, json_summary, snapshot_json):
        print(f"  [OK] {path} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
