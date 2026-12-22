"""Map analyzed tasks to existing reusable modules inside INSIGHT_SCIENCE_WORKSPACE."""

from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from task_analyzer import TaskAnalysis, analyze_task  # noqa: E402

# Registry of existing reusable modules built earlier in INSIGHT_SCIENCE_WORKSPACE
WORKSPACE_TOOL_REGISTRY: dict[str, dict[str, object]] = {
    "Mathematics": {
        "relative_path": "Advanced_Toolkit/mathematics_tools.py",
        "libraries": ["sympy"],
        "purpose": "Symbolic equation solving, systems, derivatives, integrals, and limits",
    },
    "Physics": {
        "relative_path": "Advanced_Toolkit/physics_tools.py",
        "libraries": ["numpy", "scipy"],
        "purpose": "Free-fall kinematics, energy, gravity, and numerical work integrals",
    },
    "Chemistry": {
        "relative_path": "Advanced_Toolkit/chemistry_tools.py",
        "libraries": ["stdlib (re, dataclasses)"],
        "purpose": "Formula parsing, molar mass, and percent composition (20-element IUPAC sample)",
    },
    "Biology": {
        "relative_path": "Advanced_Toolkit/biology_tools.py",
        "libraries": ["stdlib (collections)"],
        "purpose": "DNA validation, GC%, Wallace Tm estimate, reverse complement, translation",
    },
    "Data Science": {
        "relative_path": "Scientific_Data_Analysis/data_analysis_toolkit.py",
        "libraries": ["pandas", "numpy", "scipy", "statsmodels", "openpyxl"],
        "purpose": "CSV/Excel loading, quality checks, cleaning, stats, correlation, export",
    },
    "Statistics": {
        "relative_path": "Scientific_Data_Analysis/data_analysis_toolkit.py",
        "libraries": ["scipy", "statsmodels", "pandas"],
        "purpose": "Welch's t-test, one-way ANOVA, and OLS linear regression",
    },
    "Visualization": {
        "relative_path": "Science_Data_Visualization/visualization_toolkit.py",
        "libraries": ["numpy", "pandas", "matplotlib"],
        "purpose": "High-res 300 DPI line, bar, scatter, histogram, box, and pie charts",
    },
    "Machine Learning": {
        "relative_path": "Advanced_Toolkit/ml_tools.py",
        "libraries": ["numpy", "sklearn"],
        "purpose": "StandardScaler + LogisticRegression pipeline with 5-fold cross-validation",
    },
    "Reporting": {
        "relative_path": "Research_Report_Generator/report_generator.py",
        "libraries": ["reportlab", "matplotlib", "numpy"],
        "purpose": "Multi-page PDF research reports with styled tables and embedded charts",
    },
    "Research Automation": {
        "relative_path": "Research_Automation/research_workflow.py",
        "libraries": ["stdlib (json, pathlib, datetime)"],
        "purpose": "Project structure, task tracking, experiment logging, TXT/JSON summaries",
    },
}


def select_tools(
    analysis: TaskAnalysis, workspace_root: Path = WORKSPACE_ROOT
) -> list[dict[str, object]]:
    """Select relevant existing workspace modules and check that they exist on disk."""
    selected: list[dict[str, object]] = []
    seen_paths: set[str] = set()

    for domain in analysis.detected_domains:
        tool = WORKSPACE_TOOL_REGISTRY.get(domain)
        if not tool:
            continue
        rel_path = str(tool["relative_path"])
        if rel_path in seen_paths:
            continue
        seen_paths.add(rel_path)
        abs_path = workspace_root / rel_path
        selected.append(
            {
                "domain": domain,
                "relative_path": rel_path,
                "exists_in_workspace": abs_path.exists(),
                "libraries": tool["libraries"],
                "purpose": tool["purpose"],
            }
        )

    return selected


def main() -> None:
    sample = analyze_task(
        {
            "task_id": "DEMO-TS-1",
            "title": "Clean CSV, run t-test, plot chart, export PDF report",
            "domain": "Data Science",
            "prompt": "Load CSV, perform hypothesis testing with matplotlib scatter plot and PDF report.",
        }
    )
    tools = select_tools(sample)
    print("=== Tool Selector Self-Check ===")
    for item in tools:
        status = "FOUND" if item["exists_in_workspace"] else "MISSING"
        print(f"  [{status}] {item['domain']:<16} -> {item['relative_path']}")


if __name__ == "__main__":
    main()
