"""Integrated verification engine orchestrating all code & logic checks.

Combines:
- syntax_checker.py           (automated AST + py_compile)
- test_runner.py              (automated stdlib unittest)
- logic_review_checklist.py   (automated keywords + manual checklist)
- github_reference_checker.py (offline-first README/license screening)
- final_validation.py         (passed / failed / manual review summary)
"""

from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from final_validation import compile_final_validation, format_validation_text  # noqa: E402
from github_reference_checker import review_reference_list  # noqa: E402
from logic_review_checklist import build_logic_review_checklist  # noqa: E402
from syntax_checker import check_directory, check_python_file  # noqa: E402
from task_analyzer import TaskAnalysis  # noqa: E402
from test_runner import run_unittest_directory  # noqa: E402


def verify_task_solution(
    analysis: TaskAnalysis,
    target_path: str | Path,
    tests_dir: str | Path,
    output_text: str = "",
    required_keywords: list[str] | None = None,
    github_references: list[dict[str, object]] | None = None,
    allow_network: bool = False,
) -> dict[str, object]:
    """Run all automated checks plus manual-review checklists for one task."""
    target = Path(target_path)
    syntax_report = (
        check_directory(target) if target.is_dir() else check_python_file(target)
    )
    test_report = run_unittest_directory(tests_dir, pattern="test_*.py")
    logic_report = build_logic_review_checklist(
        analysis, output_text=output_text, required_keywords=required_keywords
    )
    github_report = (
        review_reference_list(github_references, allow_network=allow_network)
        if github_references
        else None
    )

    final_report = compile_final_validation(
        task_id=analysis.task_id,
        task_title=analysis.title,
        syntax_report=syntax_report,
        test_report=test_report,
        logic_report=logic_report,
        github_report=github_report,
    )

    return {
        "syntax_report": syntax_report,
        "test_report": test_report,
        "logic_report": logic_report,
        "github_report": github_report,
        "final_report": final_report,
    }


def main() -> None:
    """Self-check verifying syntax across the Handshake_Task_Assistant folder."""
    report = check_directory(SCRIPT_DIR)
    print("=== Verification Engine Self-Check ===")
    print(
        f"Directory syntax check: {report['passed']}/{report['total_files']} files passed "
        f"(all_passed={report['all_passed']})"
    )


if __name__ == "__main__":
    main()
