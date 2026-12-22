"""Build reusable solution drafts and import scaffolds for Handshake tasks.

Never auto-submits anything and always marks draft scaffolds as requiring
verification and manual human review before final submission.
"""

from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from task_analyzer import TaskAnalysis, analyze_task  # noqa: E402
from tool_selector import select_tools  # noqa: E402


def _module_import_hint(rel_path: str) -> str:
    """Convert 'Folder/module.py' into a readable Python import comment."""
    no_ext = rel_path[:-3] if rel_path.endswith(".py") else rel_path
    dotted = no_ext.replace("/", ".").replace("\\", ".")
    return f"# from {dotted} import <helper_function>"


def build_solution_scaffold(
    analysis: TaskAnalysis, selected_tools: list[dict[str, object]]
) -> dict[str, object]:
    """Generate a structured solution scaffold dictionary and starter Python source."""
    import_lines = [
        _module_import_hint(str(tool["relative_path"]))
        for tool in selected_tools
        if tool.get("exists_in_workspace")
    ]
    if not import_lines:
        import_lines = ["# No domain-specific workspace module matched; use Python stdlib."]

    code_lines = [
        f'"""Solution draft for {analysis.task_id}: {analysis.title}.',
        "",
        "IMPORTANT: This is an auto-generated draft scaffold.",
        "Complete domain logic, run automated checks, and perform manual review",
        "before submitting anything on Handshake.",
        '"""',
        "",
        *import_lines,
        "",
        "",
        "def solve_task() -> dict[str, object]:",
        f'    """Implement solution steps for domains: {", ".join(analysis.detected_domains)}."""',
        "    # TODO: Load verified inputs and replace placeholder output below.",
        "    return {",
        f'        "task_id": "{analysis.task_id}",',
        f'        "title": "{analysis.title}",',
        '        "status": "draft_requires_human_review",',
        '        "verified_outputs": [],',
        "    }",
        "",
        "",
        'if __name__ == "__main__":',
        "    result = solve_task()",
        "    print(result)",
        "",
    ]

    return {
        "task_id": analysis.task_id,
        "title": analysis.title,
        "domains": analysis.detected_domains,
        "recommended_tools": [str(t["relative_path"]) for t in selected_tools],
        "auto_submit_allowed": False,
        "scaffold_code": "\n".join(code_lines),
    }


def write_scaffold_if_new(scaffold: dict[str, object], output_path: str | Path) -> Path:
    """Write starter scaffold code only if output_path does not already exist."""
    path = Path(output_path)
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(str(scaffold["scaffold_code"]), encoding="utf-8")
    return path


def main() -> None:
    analysis = analyze_task(
        {
            "task_id": "DEMO-SB-1",
            "title": "Calculate glucose molar mass",
            "domain": "Chemistry",
            "prompt": "Compute molar mass of C6H12O6 and verify percent composition.",
        }
    )
    tools = select_tools(analysis)
    scaffold = build_solution_scaffold(analysis, tools)
    print("=== Solution Builder Self-Check ===")
    print(f"Auto-submit allowed: {scaffold['auto_submit_allowed']}")
    print(scaffold["scaffold_code"])


if __name__ == "__main__":
    main()
