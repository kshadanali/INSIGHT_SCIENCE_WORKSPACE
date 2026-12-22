"""Logic review checklist separating automated checks from manual review items.

Covers:
- Task requirements alignment
- Scientific calculations and units
- Edge cases & boundary conditions
- Expected output format & completeness
"""

from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from task_analyzer import TaskAnalysis, analyze_task  # noqa: E402


def build_logic_review_checklist(
    analysis: TaskAnalysis,
    output_text: str = "",
    required_keywords: list[str] | None = None,
) -> dict[str, object]:
    """Generate automated keyword/structure checks plus explicit manual review items."""
    automated_checks: list[dict[str, object]] = []

    # Automated check 1: Expected output text is non-empty when supplied
    if output_text:
        automated_checks.append(
            {
                "id": "AUTO-LOGIC-01",
                "category": "Output Expectations",
                "check_type": "automated",
                "description": "Produced output text is non-empty.",
                "status": "PASSED",
                "details": f"Output length: {len(output_text)} characters.",
            }
        )
    else:
        automated_checks.append(
            {
                "id": "AUTO-LOGIC-01",
                "category": "Output Expectations",
                "check_type": "automated",
                "description": "Produced output text is non-empty.",
                "status": "MANUAL_REVIEW",
                "details": "No output text supplied to automated checker; inspect output manually.",
            }
        )

    # Automated check 2: Required keywords present in output (if specified)
    if required_keywords:
        missing = [
            kw for kw in required_keywords if kw.lower() not in output_text.lower()
        ]
        automated_checks.append(
            {
                "id": "AUTO-LOGIC-02",
                "category": "Task Requirements",
                "check_type": "automated",
                "description": f"Expected output references required terms: {required_keywords}",
                "status": "PASSED" if not missing else "FAILED",
                "details": "All required terms found." if not missing else f"Missing: {missing}",
            }
        )

    # Manual review items: CANNOT be fully guaranteed by syntax/unit checks alone
    manual_items: list[dict[str, object]] = [
        {
            "id": "MAN-01",
            "category": "Task Requirements",
            "check_type": "manual_review",
            "question": f"Does the solution answer EVERY requirement stated in '{analysis.title}'?",
            "status": "MANUAL_REVIEW",
        },
        {
            "id": "MAN-02",
            "category": "Calculations & Units",
            "check_type": "manual_review",
            "question": "Are equations, sign conventions, physical constants, and units verified independently?",
            "status": "MANUAL_REVIEW",
        },
        {
            "id": "MAN-03",
            "category": "Edge Cases",
            "check_type": "manual_review",
            "question": "Are zero/negative/empty/missing-value/boundary inputs handled gracefully?",
            "status": "MANUAL_REVIEW",
        },
        {
            "id": "MAN-04",
            "category": "Assumptions & Reproducibility",
            "check_type": "manual_review",
            "question": "Are modeling assumptions, synthetic vs. real data notes, and rounding clearly documented?",
            "status": "MANUAL_REVIEW",
        },
        {
            "id": "MAN-05",
            "category": "Output Expectations",
            "check_type": "manual_review",
            "question": "Do exported tables, charts, or files match the exact format requested by the task?",
            "status": "MANUAL_REVIEW",
        },
    ]

    # Add domain-specific manual check when constraints exist
    if analysis.constraints:
        manual_items.append(
            {
                "id": "MAN-06",
                "category": "Task Constraints",
                "check_type": "manual_review",
                "question": f"Confirm all constraints satisfied: {analysis.constraints}",
                "status": "MANUAL_REVIEW",
            }
        )

    return {
        "task_id": analysis.task_id,
        "automated_checks": automated_checks,
        "manual_review_items": manual_items,
        "note": (
            "Automated checks verify basic structure/keywords only. "
            "Human judgment is required for scientific correctness and edge cases."
        ),
    }


def main() -> None:
    sample = analyze_task(
        {
            "task_id": "DEMO-LR-1",
            "title": "Projectile motion range verification",
            "domain": "Physics",
            "prompt": "Compute range and max height with units.",
            "constraints": ["Neglect air drag and document assumption"],
        }
    )
    checklist = build_logic_review_checklist(
        sample,
        output_text="Time of flight: 3.28 s, Maximum height: 13.17 m, Range: 62.76 m",
        required_keywords=["height", "range", "m"],
    )
    print("=== Logic Review Checklist Self-Check ===")
    print(f"Automated checks   : {len(checklist['automated_checks'])}")
    for item in checklist["automated_checks"]:
        print(f"  [{item['status']}] {item['id']} ({item['check_type']}): {item['description']}")
    print(f"Manual review items: {len(checklist['manual_review_items'])}")
    for item in checklist["manual_review_items"]:
        print(f"  [{item['status']}] {item['id']} ({item['check_type']}): {item['question']}")


if __name__ == "__main__":
    main()
