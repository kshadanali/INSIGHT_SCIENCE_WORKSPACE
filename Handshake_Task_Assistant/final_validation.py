"""Final validation report generator separating Passed, Failed, and Manual Review."""

from datetime import datetime, timezone
import json
from pathlib import Path


def compile_final_validation(
    task_id: str,
    task_title: str,
    syntax_report: dict[str, object],
    test_report: dict[str, object],
    logic_report: dict[str, object],
    github_report: dict[str, object] | None = None,
) -> dict[str, object]:
    """Combine all verification outputs into a single final validation checklist."""
    passed_items: list[dict[str, object]] = []
    failed_items: list[dict[str, object]] = []
    manual_review_items: list[dict[str, object]] = []

    # 1. Automated syntax check results
    syntax_results = syntax_report.get("results") or [syntax_report]
    for res in syntax_results:
        entry = {
            "category": "Syntax Check",
            "check_type": "automated",
            "target": res.get("target", "unknown"),
            "details": res.get("message", ""),
        }
        if res.get("passed"):
            passed_items.append(entry)
        else:
            line = res.get("line")
            if line is not None:
                entry["details"] = f"Line {line}: {res.get('error_type')} — {res.get('message')}"
            failed_items.append(entry)

    # 2. Automated unittest results
    test_entry = {
        "category": "Automated Tests (unittest)",
        "check_type": "automated",
        "target": test_report.get("source", "unittest"),
        "details": (
            f"tests_run={test_report.get('tests_run', 0)}, "
            f"passed={test_report.get('passed', 0)}, "
            f"failed={test_report.get('failed', 0)}, "
            f"errors={test_report.get('errors', 0)}"
        ),
    }
    if test_report.get("all_passed") and int(test_report.get("tests_run", 0)) > 0:
        passed_items.append(test_entry)
    elif int(test_report.get("tests_run", 0)) == 0:
        manual_review_items.append(
            {
                **test_entry,
                "details": "No automated unit tests were discovered; add tests or verify manually.",
            }
        )
    else:
        failed_items.append(test_entry)

    # 3. Logic review checklist (strictly separating automated vs. manual items)
    for item in logic_report.get("automated_checks", []):
        entry = {
            "category": f"Logic Check ({item.get('category')})",
            "check_type": "automated",
            "target": item.get("id", "AUTO"),
            "details": f"{item.get('description')} — {item.get('details')}",
        }
        status = item.get("status")
        if status == "PASSED":
            passed_items.append(entry)
        elif status == "FAILED":
            failed_items.append(entry)
        else:
            manual_review_items.append(entry)

    for item in logic_report.get("manual_review_items", []):
        manual_review_items.append(
            {
                "category": f"Manual Logic Review ({item.get('category')})",
                "check_type": "manual_review",
                "target": item.get("id", "MAN"),
                "details": item.get("question", ""),
            }
        )

    # 4. GitHub reference screening (optional)
    if github_report:
        for ref in github_report.get("references", []):
            entry = {
                "category": "GitHub Reference Screen",
                "check_type": "automated_metadata_screen",
                "target": ref.get("repository", "unknown"),
                "details": f"license={ref.get('license')} | {ref.get('license_guidance')}",
            }
            if ref.get("status") == "PASSED":
                passed_items.append(entry)
            else:
                manual_review_items.append(entry)

    # Overall readiness decision (NEVER auto-submits!)
    if failed_items:
        overall_status = "BLOCKED_FIX_FAILURES"
    else:
        overall_status = "READY_FOR_MANUAL_REVIEW"

    return {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "task_id": task_id,
        "task_title": task_title,
        "overall_status": overall_status,
        "auto_submit_allowed": False,
        "submission_notice": (
            "Manual human approval is required before submitting any task on Handshake."
        ),
        "counts": {
            "passed": len(passed_items),
            "failed": len(failed_items),
            "manual_review": len(manual_review_items),
        },
        "passed": passed_items,
        "failed": failed_items,
        "manual_review": manual_review_items,
    }


def format_validation_text(report: dict[str, object]) -> str:
    """Format a compiled validation report dictionary as readable plain text."""
    counts = report["counts"]
    lines = [
        "================================================================",
        "HANDSHAKE TASK FINAL VALIDATION CHECKLIST",
        "================================================================",
        f"Task ID        : {report['task_id']}",
        f"Task Title     : {report['task_title']}",
        f"Generated At   : {report['generated_at_utc']}",
        f"Overall Status : {report['overall_status']}",
        f"Auto-Submit    : {report['auto_submit_allowed']} ({report['submission_notice']})",
        f"Summary Counts : PASSED={counts['passed']} | FAILED={counts['failed']} | MANUAL_REVIEW={counts['manual_review']}",
        "",
        f"[PASSED] Automated Checks ({counts['passed']})",
    ]
    for item in report["passed"]:
        lines.append(f"  + [{item['check_type']}] {item['category']} | {item['target']}: {item['details']}")

    lines.extend(["", f"[FAILED] Automated Checks ({counts['failed']})"])
    if report["failed"]:
        for item in report["failed"]:
            lines.append(f"  - [{item['check_type']}] {item['category']} | {item['target']}: {item['details']}")
    else:
        lines.append("  (none)")

    lines.extend(["", f"[MANUAL REVIEW REQUIRED] ({counts['manual_review']})"])
    for item in report["manual_review"]:
        lines.append(f"  ? [{item['check_type']}] {item['category']} | {item['target']}: {item['details']}")

    lines.append("================================================================")
    return "\n".join(lines) + "\n"


def save_validation_report(
    report: dict[str, object], output_dir: str | Path
) -> tuple[Path, Path]:
    """Save final validation checklist in both TXT and JSON formats."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    txt_path = out / "final_validation_report.txt"
    json_path = out / "final_validation_report.json"

    txt_path.write_text(format_validation_text(report), encoding="utf-8")
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return txt_path, json_path


def main() -> None:
    """Standalone self-check demonstrating Passed / Failed / Manual Review output."""
    demo = compile_final_validation(
        task_id="DEMO-FV-1",
        task_title="Sample Final Validation Check",
        syntax_report={"target": "demo.py", "passed": True, "message": "Syntax OK"},
        test_report={"source": "demo_tests", "tests_run": 2, "passed": 2, "failed": 0, "errors": 0, "all_passed": True},
        logic_report={
            "automated_checks": [
                {
                    "id": "AUTO-LOGIC-01",
                    "category": "Output Expectations",
                    "description": "Output non-empty",
                    "status": "PASSED",
                    "details": "42 chars",
                }
            ],
            "manual_review_items": [
                {
                    "id": "MAN-01",
                    "category": "Calculations & Units",
                    "question": "Verify physical units independently.",
                }
            ],
        },
    )
    print(format_validation_text(demo))


if __name__ == "__main__":
    main()
