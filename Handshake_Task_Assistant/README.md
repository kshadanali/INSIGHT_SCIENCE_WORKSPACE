## Completed Task Example: HS-PHYS-001

### Projectile Motion Verification

A task-specific Physics implementation is available in:

`outputs/HS-PHYS-001/`

Files:
- `projectile_solution.py` - Projectile motion calculations.
- `run_validation.py` - Task-specific validation runner.
- `results_report.txt` - Scientific calculation report.
- `validation_results.txt` - Final validation summary.
- `validation_results.json` - Machine-readable validation results.

### Calculation Inputs

- Initial speed: 25.0 m/s
- Launch angle: 40.0 degrees
- Gravity: 9.80665 m/s²

### Verified Results

- Time of flight: 3.2773 seconds
- Maximum height: 13.1663 meters
- Horizontal range: 62.7640 meters

### Testing

- Automated unit tests: 10
- Passed: 10
- Failed: 0
- Python syntax checks: Passed

Assumptions:
- Air resistance is neglected.
- Launch and landing heights are equal.
- Gravity is constant.

Final status: READY_FOR_MANUAL_REVIEW.

GitHub reference licensing and final task compliance
still require human review.# Handshake Task Assistant (Step 13 System)

An offline-first task planning, workspace tool-selection, code verification, and public GitHub reference screening system inside `INSIGHT_SCIENCE_WORKSPACE`.

Built strictly with Python's standard library (including **`unittest`** instead of `pytest`) plus already installed workspace scientific modules. Requires **no extra packages**, **no paid APIs**, **no API keys**, and **never auto-submits tasks to Handshake**.

## Included Files (13 Files)

### Core Planning & Orchestration
| File | Purpose |
| :--- | :--- |
| [`task_analyzer.py`](./task_analyzer.py) | Extracts domains, matched keywords, complexity, and verification flags from a task spec |
| [`task_planner.py`](./task_planner.py) | Generates ordered execution plans distinguishing `automated` vs. `manual_review` steps |
| [`tool_selector.py`](./tool_selector.py) | Maps detected domains to existing reusable modules across `INSIGHT_SCIENCE_WORKSPACE` and verifies they exist |
| [`solution_builder.py`](./solution_builder.py) | Produces draft Python solution scaffolds with workspace import hints and `auto_submit_allowed: False` |
| [`verification_engine.py`](./verification_engine.py) | Orchestrates syntax, unit tests, logic checklist, offline GitHub screening, and final validation |
| [`sample_tasks.json`](./sample_tasks.json) | Synthetic sample tasks across Physics, Data Science, and Mathematics plus demo GitHub metadata |
| [`main.py`](./main.py) | Complete offline demo runner exercising all modules and writing validation reports |

### Code Verification & GitHub Research System
| File | Purpose |
| :--- | :--- |
| [`syntax_checker.py`](./syntax_checker.py) | Checks Python syntax errors via `ast.parse` and `py_compile` (files, directories, or strings) |
| [`test_runner.py`](./test_runner.py) | Runs automated tests using built-in `unittest` (reports whether `pytest` is installed) |
| [`logic_review_checklist.py`](./logic_review_checklist.py) | Checks output expectations/keywords automatically and lists explicit manual-review checks for logic, units, and edge cases |
| [`github_reference_checker.py`](./github_reference_checker.py) | Offline-first helper for screening public GitHub README summaries, SPDX licenses, and citations (warns never to copy code blindly; `allow_network=False` by default) |
| [`final_validation.py`](./final_validation.py) | Compiles `PASSED`, `FAILED`, and `MANUAL_REVIEW` checklists in TXT and JSON formats |
| [`README.md`](./README.md) | Documentation, usage commands, and safety rules |

## Reused Existing Workspace Modules

`tool_selector.py` links tasks directly to modules already built in this workspace (without modifying them):

- `Advanced_Toolkit/mathematics_tools.py`
- `Advanced_Toolkit/physics_tools.py`
- `Advanced_Toolkit/chemistry_tools.py`
- `Advanced_Toolkit/biology_tools.py`
- `Advanced_Toolkit/ml_tools.py`
- `Scientific_Data_Analysis/data_analysis_toolkit.py`
- `Science_Data_Visualization/visualization_toolkit.py`
- `Research_Report_Generator/report_generator.py`
- `Research_Automation/research_workflow.py`

## How to Run (Using `.venv`)

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`):

```powershell
# Run the complete offline demo & verification report
.\.venv\Scripts\python.exe Handshake_Task_Assistant\main.py

# Run individual module self-checks
.\.venv\Scripts\python.exe Handshake_Task_Assistant\syntax_checker.py
.\.venv\Scripts\python.exe Handshake_Task_Assistant\test_runner.py
.\.venv\Scripts\python.exe Handshake_Task_Assistant\logic_review_checklist.py
.\.venv\Scripts\python.exe Handshake_Task_Assistant\github_reference_checker.py
.\.venv\Scripts\python.exe Handshake_Task_Assistant\final_validation.py
```

Outputs from `main.py` are written to `Handshake_Task_Assistant\outputs\demo_run\`:

- `hs_phys_001_draft.py` (starter solution scaffold)
- `tests\test_physics_demo.py` (offline `unittest` suite reusing `Advanced_Toolkit/physics_tools.py`)
- `final_validation_report.txt`
- `final_validation_report.json`

## Automated vs. Manual Verification

- **Automated checks:** Python syntax (`ast` + `py_compile`), `unittest` test execution, output keyword/non-empty checks, and repository metadata/license screening.
- **Manual review items:** Requirement completeness, independent calculation/unit verification, edge-case handling, assumptions/rounding, output formatting, and final legal/citation review.

## Guardrails

- **No auto-submission:** Every report explicitly enforces `auto_submit_allowed: False`.
- **No blind code copying:** `github_reference_checker.py` screens README/license/citation metadata and flags unclear/missing/copyleft licenses for manual review.
- **No paid APIs or API keys:** Works 100% offline by default (`allow_network=False`).
- **No extra installs:** Uses Python's built-in `unittest` instead of `pytest`.
