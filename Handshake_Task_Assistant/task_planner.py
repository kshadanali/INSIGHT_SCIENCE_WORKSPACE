"""Generate an ordered execution plan separating automated and manual steps."""

from dataclasses import asdict, dataclass
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from task_analyzer import TaskAnalysis, analyze_task  # noqa: E402


@dataclass(frozen=True)
class PlanStep:
    """Represents one step inside a structured task execution plan."""

    step_number: int
    phase: str
    description: str
    mode: str  # "automated" or "manual_review"
    owner_hint: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def build_execution_plan(analysis: TaskAnalysis) -> list[PlanStep]:
    """Create a clear step-by-step plan for completing and verifying a task."""
    steps: list[PlanStep] = [
        PlanStep(
            1,
            "Preparation",
            f"Confirm task requirements, inputs ({len(analysis.input_requirements)}), and outputs ({len(analysis.expected_outputs)}).",
            "manual_review",
            "Human reviewer",
        ),
        PlanStep(
            2,
            "Tool Selection",
            f"Select reusable workspace modules for domains: {', '.join(analysis.detected_domains)}.",
            "automated",
            "tool_selector.py",
        ),
    ]
    step_num = 3

    if analysis.requires_github_research:
        steps.append(
            PlanStep(
                step_num,
                "GitHub Research",
                "Inspect public reference READMEs and licenses (do NOT copy code blindly).",
                "automated",
                "github_reference_checker.py",
            )
        )
        step_num += 1

    steps.append(
        PlanStep(
            step_num,
            "Implementation",
            "Build Python solution scaffold reusing verified workspace modules.",
            "automated",
            "solution_builder.py",
        )
    )
    step_num += 1

    if analysis.requires_code_verification:
        steps.extend(
            [
                PlanStep(
                    step_num,
                    "Syntax Check",
                    "Verify Python syntax using AST parsing and py_compile.",
                    "automated",
                    "syntax_checker.py",
                ),
                PlanStep(
                    step_num + 1,
                    "Automated Tests",
                    "Execute unit tests via Python's built-in unittest module.",
                    "automated",
                    "test_runner.py",
                ),
            ]
        )
        step_num += 2

    steps.extend(
        [
            PlanStep(
                step_num,
                "Logic & Edge-Case Review",
                "Verify calculations, units, assumptions, edge cases, and output expectations.",
                "manual_review",
                "logic_review_checklist.py + Human reviewer",
            ),
            PlanStep(
                step_num + 1,
                "Final Validation",
                "Generate passed/failed/manual-review report. Never auto-submit to Handshake.",
                "automated",
                "final_validation.py",
            ),
            PlanStep(
                step_num + 2,
                "Human Submission Gate",
                "Manually inspect report and submit the task on Handshake yourself if approved.",
                "manual_review",
                "User (explicit manual action)",
            ),
        ]
    )
    return steps


def main() -> None:
    sample = analyze_task(
        {
            "task_id": "DEMO-TP-1",
            "title": "Analyze CSV dataset and compare groups",
            "domain": "Data Science",
            "prompt": "Use Python to clean a CSV dataset, run a t-test, and review GitHub references.",
            "inputs": ["dataset.csv"],
            "expected_outputs": ["Cleaned CSV", "Test report"],
            "constraints": ["No extra installs"],
        }
    )
    plan = build_execution_plan(sample)
    print("=== Task Planner Self-Check ===")
    for step in plan:
        print(f"  {step.step_number}. [{step.mode:<13}] {step.phase}: {step.description}")


if __name__ == "__main__":
    main()
