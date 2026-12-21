# Research Automation Toolkit

A reusable scientific research workflow and project automation toolkit inside `INSIGHT_SCIENCE_WORKSPACE`, built purely with the Python standard library using the existing `.venv` environment (no extra packages required).

## Included Files

| File | Description |
| :--- | :--- |
| [`task_manager.py`](./task_manager.py) | Reusable task tracker supporting `Pending`, `In Progress`, and `Completed` statuses with validation and progress summaries |
| [`research_workflow.py`](./research_workflow.py) | Core `ResearchWorkflow` engine for project creation, folder organization, experiment metadata, input data tracking, analysis results, and TXT/JSON summary export |
| [`sample_research_project.json`](./sample_research_project.json) | Synthetic sample research project template with tasks, experiments, tracked CSV inputs, and analysis results |
| [`run_workflow.py`](./run_workflow.py) | Automated runner that loads the sample project, performs live updates in memory (leaving the template untouched), organizes output subfolders, and exports TXT + JSON summaries |
| [`README.md`](./README.md) | Setup, usage, and beginner-friendly examples |

## Features

- **Project creation & folder organization:** Automatically creates `raw_data/`, `experiments/`, `analysis/`, and `reports/` folders under `outputs/<project_id>/`.
- **Validated task tracking:** Add tasks, filter by status, update statuses (`Pending`, `In Progress`, `Completed`), and compute completion percentages.
- **Experiment metadata logging:** Record experiment IDs, dates, parameters, statuses, and notes.
- **Input data file tracking:** Register dataset paths, formats, descriptions, and automatically verify whether tracked files exist in the workspace.
- **Analysis result tracking:** Log methods, quantitative metrics, summaries, and linked output artifacts.
- **Automated summaries:** Exports both `workflow_summary.txt` and `workflow_summary.json` plus a full `project_state_snapshot.json`.

## How to Run (Using `.venv`)

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`):

```powershell
# Standalone task tracker demo
.\.venv\Scripts\python.exe Research_Automation\task_manager.py

# Standalone workflow module self-check
.\.venv\Scripts\python.exe Research_Automation\research_workflow.py

# Run the complete sample automation workflow
.\.venv\Scripts\python.exe Research_Automation\run_workflow.py
```

## Example: Create Your Own Project in Python

```python
from Research_Automation.research_workflow import ResearchWorkflow

wf = ResearchWorkflow.create_project(
    project_id="MY-PROJ-001",
    title="Catalyst Comparison Study",
    domain="Chemistry",
    lead="Your Name",
    objective="Evaluate yield across three reaction temperatures.",
)

wf.tasks.add_task("T-1", "Prepare synthetic dataset", owner="You", status="Completed")
wf.tasks.add_task("T-2", "Run statistical tests", owner="You", status="In Progress")
wf.record_experiment("E-1", "Baseline 25 C", {"temp_c": 25.0, "replicates": 3})
wf.register_input_file("D-1", "Data_Files/trials.csv", "CSV", "Raw trial log")
wf.record_analysis_result("R-1", "Mean Yield", "Pandas", {"mean_pct": 84.2}, "Strong yield.")

folders = wf.setup_project_structure("Research_Automation/outputs")
wf.export_summaries(folders["reports"])
```

## Notes

- Uses only Python standard libraries (`collections`, `datetime`, `json`, `pathlib`, `sys`, `typing`).
- `sample_research_project.json` contains **synthetic demonstration data** and is never modified when running `run_workflow.py`.
