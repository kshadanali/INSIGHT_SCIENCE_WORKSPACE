
"""Task-specific final validation for HS-PHYS-001."""

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
TASK_DIR = Path(__file__).resolve().parent
TEST_DIR = BASE_DIR / "tests"

SOLUTION_FILE = TASK_DIR / "projectile_solution.py"
TEST_FILE = TEST_DIR / "test_projectile_motion.py"
RESULTS_FILE = TASK_DIR / "results_report.txt"

PYTHON = sys.executable


def check_syntax():
    files = [SOLUTION_FILE, TEST_FILE]
    results = []

    for file_path in files:
        try:
            source = file_path.read_text(encoding="utf-8")
            compile(source, str(file_path), "exec")
            results.append({
                "check": file_path.name,
                "status": "PASS",
                "details": "Python syntax valid",
            })
        except Exception as error:
            results.append({
                "check": file_path.name,
                "status": "FAIL",
                "details": str(error),
            })

    return results


def run_tests():
    command = [
        PYTHON,
        "-m",
        "unittest",
        "discover",
        "-s",
        str(TEST_DIR),
        "-p",
        "test_*.py",
        "-v",
    ]

    process = subprocess.run(
        command,
        capture_output=True,
        text=True,
        cwd=BASE_DIR,
    )

    output = process.stdout + process.stderr

    return {
        "return_code": process.returncode,
        "status": "PASS" if process.returncode == 0 else "FAIL",
        "output": output.strip(),
    }


def verify_report():
    if not RESULTS_FILE.exists():
        return {
            "status": "FAIL",
            "details": "Results report not found.",
        }

    content = RESULTS_FILE.read_text(encoding="utf-8")

    required_items = [
        "25.0 m/s",
        "40.0 degrees",
        "3.2773 seconds",
        "13.1663 meters",
        "62.7640 meters",
        "Air resistance is neglected.",
    ]

    missing = [
        item for item in required_items
        if item not in content
    ]

    if missing:
        return {
            "status": "FAIL",
            "details": f"Missing report items: {missing}",
        }

    return {
        "status": "PASS",
        "details": "Required inputs, results and assumptions found.",
    }


def main():
    print("=" * 65)
    print("HS-PHYS-001 TASK-SPECIFIC FINAL VALIDATION")
    print("=" * 65)

    syntax_results = check_syntax()
    test_results = run_tests()
    report_results = verify_report()

    passed = sum(
        item["status"] == "PASS"
        for item in syntax_results
    )

    failed = sum(
        item["status"] == "FAIL"
        for item in syntax_results
    )

    test_passed = test_results["status"] == "PASS"
    report_passed = report_results["status"] == "PASS"

    passed += int(test_passed) + int(report_passed)

    failed += int(not test_passed) + int(not report_passed)

    manual_review = [
        "Independently review physical assumptions and SI units.",
        "Review GitHub reference metadata and license compatibility.",
        "Confirm task requirements before any Handshake submission.",
    ]

    overall = (
        "BLOCKED_FIX_FAILURES"
        if failed
        else "READY_FOR_MANUAL_REVIEW"
    )

    result = {
        "task_id": "HS-PHYS-001",
        "task_title": "Projectile Motion Verification and Reference Review",
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "overall_status": overall,
        "auto_submit_allowed": False,
        "counts": {
            "passed": passed,
            "failed": failed,
            "manual_review": len(manual_review),
        },
        "syntax_checks": syntax_results,
        "unit_tests": test_results,
        "report_check": report_results,
        "manual_review_items": manual_review,
    }

    output_json = TASK_DIR / "validation_results.json"
    output_txt = TASK_DIR / "validation_results.txt"

    output_json.write_text(
        json.dumps(result, indent=2),
        encoding="utf-8",
    )

    lines = [
        "HS-PHYS-001 FINAL VALIDATION",
        "=" * 65,
        f"Overall status: {overall}",
        f"Passed: {passed}",
        f"Failed: {failed}",
        f"Manual review: {len(manual_review)}",
        "",
        "SYNTAX CHECKS:",
    ]

    for item in syntax_results:
        lines.append(
            f"{item['status']} | {item['check']} | {item['details']}"
        )

    lines.extend([
        "",
        "UNIT TESTS:",
        f"Status: {test_results['status']}",
        test_results["output"],
        "",
        "REPORT CHECK:",
        f"{report_results['status']} | {report_results['details']}",
        "",
        "MANUAL REVIEW REQUIRED:",
    ])

    lines.extend(f"- {item}" for item in manual_review)

    lines.extend([
        "",
        "Automatic Handshake submission: DISABLED",
    ])

    output_txt.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )

    print("\n" + "\n".join(lines))
    print("\nSaved:", output_txt)
    print("Saved:", output_json)


if __name__ == "__main__":
    main()
