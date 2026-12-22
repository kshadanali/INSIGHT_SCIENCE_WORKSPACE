"""End-to-end offline demo runner for Handshake_Task_Assistant.

Demonstrates:
1. Loading synthetic sample tasks from `sample_tasks.json`.
2. Analyzing tasks, building execution plans, and selecting existing workspace modules.
3. Generating a solution scaffold (never auto-submitting).
4. Running an offline code verification demo:
   - Syntax check across all Python files in Handshake_Task_Assistant/
   - Intentional bad-syntax check (in memory) proving error detection works
   - Automated unittest suite reusing `Advanced_Toolkit/physics_tools.py`
   - Logic review checklist (separating automated checks from manual review)
   - Offline GitHub reference screening (no API keys, no network calls)
   - Final validation report saved in TXT and JSON formats
"""

import json
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = SCRIPT_DIR.parent
for path_entry in (str(SCRIPT_DIR), str(WORKSPACE_ROOT)):
    if path_entry not in sys.path:
        sys.path.insert(0, path_entry)

from final_validation import format_validation_text, save_validation_report  # noqa: E402
from solution_builder import build_solution_scaffold, write_scaffold_if_new  # noqa: E402
from syntax_checker import check_code_string, check_directory  # noqa: E402
from task_analyzer import analyze_task  # noqa: E402
from task_planner import build_execution_plan  # noqa: E402
from tool_selector import select_tools  # noqa: E402
from verification_engine import verify_task_solution  # noqa: E402

# Create an offline unittest demo file that reuses Advanced_Toolkit/physics_tools.py
DEMO_TEST_CODE = '''"""Offline unit tests reusing Advanced_Toolkit/physics_tools.py."""

from pathlib import Path
import sys
import unittest

import numpy as np
from scipy import constants

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from Advanced_Toolkit.physics_tools import (  # noqa: E402
    free_fall_position,
    gravitational_force_n,
    kinetic_energy_j,
    potential_energy_j,
)


class TestPhysicsToolkitDemo(unittest.TestCase):
    def test_energy_conservation(self) -> None:
        mass, height = 2.5, 10.0
        pe = potential_energy_j(mass, height)
        speed = float(np.sqrt(2.0 * constants.g * height))
        ke = kinetic_energy_j(mass, speed)
        self.assertAlmostEqual(pe, ke, places=6)

    def test_free_fall_clamps_at_ground(self) -> None:
        times = np.array([0.0, 10.0])
        heights = free_fall_position(times, initial_height_m=20.0)
        self.assertAlmostEqual(float(heights[0]), 20.0, places=6)
        self.assertEqual(float(heights[1]), 0.0)

    def test_gravitational_force_rejects_zero_distance(self) -> None:
        with self.assertRaises(ValueError):
            gravitational_force_n(10.0, 10.0, 0.0)


if __name__ == "__main__":
    unittest.main()
'''


def main() -> None:
    sample_tasks_path = SCRIPT_DIR / "sample_tasks.json"
    tasks = json.loads(sample_tasks_path.read_text(encoding="utf-8"))

    demo_out_dir = SCRIPT_DIR / "outputs" / "demo_run"
    demo_tests_dir = demo_out_dir / "tests"
    demo_tests_dir.mkdir(parents=True, exist_ok=True)

    # 1. Demonstrate task analysis, planning, and workspace tool selection across all tasks
    print("=== Step 1: Analyzing Sample Tasks & Reusing Workspace Modules ===")
    analyses = []
    for raw_task in tasks:
        analysis = analyze_task(raw_task)
        plan = build_execution_plan(analysis)
        tools = select_tools(analysis, workspace_root=WORKSPACE_ROOT)
        analyses.append((raw_task, analysis, plan, tools))
        found_tools = [t["relative_path"] for t in tools if t["exists_in_workspace"]]
        print(
            f"  [{analysis.task_id}] {analysis.title} "
            f"| complexity={analysis.complexity} | tools={found_tools}"
        )

    # 2. Primary offline code verification demo using Task 1 (HS-PHYS-001)
    primary_raw, primary_analysis, primary_plan, primary_tools = analyses[0]
    scaffold = build_solution_scaffold(primary_analysis, primary_tools)

    scaffold_path = demo_out_dir / "hs_phys_001_draft.py"
    if not scaffold_path.exists():
        write_scaffold_if_new(scaffold, scaffold_path)

    test_file = demo_tests_dir / "test_physics_demo.py"
    if not test_file.exists():
        test_file.write_text(DEMO_TEST_CODE, encoding="utf-8")

    # 3. Verify syntax across the entire Handshake_Task_Assistant module directory
    module_syntax = check_directory(SCRIPT_DIR)
    print(
        f"\n=== Step 2: Module Syntax Check ===\n"
        f"  Passed: {module_syntax['passed']}/{module_syntax['total_files']} Python files"
    )

    # Also demonstrate catching an intentional syntax error (in memory only!)
    bad_syntax_demo = check_code_string(
        "def invalid_example(speed\n    return speed * 2\n", label="intentional_error_demo.py"
    )
    print(
        f"  Intentional bad-syntax caught: passed={bad_syntax_demo['passed']} "
        f"(line {bad_syntax_demo['line']}, {bad_syntax_demo['error_type']}: {bad_syntax_demo['message']})"
    )

    # 4. Run full integrated verification engine (100% offline, unittest, no API keys)
    sample_output_text = (
        "Initial speed = 25.0 m/s, angle = 40.0 deg | "
        "Time of flight = 3.28 s | Maximum height = 13.17 m | Horizontal range = 62.76 m"
    )
    verification = verify_task_solution(
        analysis=primary_analysis,
        target_path=SCRIPT_DIR,
        tests_dir=demo_tests_dir,
        output_text=sample_output_text,
        required_keywords=list(primary_raw.get("required_keywords", [])),
        github_references=list(primary_raw.get("reference_repos", [])),
        allow_network=False,
    )

    # 5. Save final validation checklist (TXT & JSON)
    txt_report, json_report = save_validation_report(
        verification["final_report"], demo_out_dir
    )

    print("\n" + format_validation_text(verification["final_report"]))
    print("=== Execution Plan (HS-PHYS-001) ===")
    for step in primary_plan:
        print(f"  {step.step_number}. [{step.mode:<13}] {step.phase}: {step.description}")

    print("\n=== Demo Artifacts Generated ===")
    for artifact in (scaffold_path, test_file, txt_report, json_report):
        print(f"  [OK] {artifact} ({artifact.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
