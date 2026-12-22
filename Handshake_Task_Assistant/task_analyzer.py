"""Analyze Handshake science task specifications into structured metadata."""

from dataclasses import asdict, dataclass
import re

DOMAIN_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Mathematics": ("equation", "calculus", "derivative", "integral", "matrix", "sympy", "proof", "algebra"),
    "Physics": ("velocity", "force", "energy", "projectile", "kinematics", "gravity", "oscillator", "physics", "unit"),
    "Chemistry": ("molar", "molecule", "formula", "reaction", "stoichiometry", "yield", "catalyst", "chemistry", "ph"),
    "Biology": ("dna", "rna", "sequence", "gc content", "codon", "gene", "protein", "biology", "fasta"),
    "Data Science": ("csv", "excel", "pandas", "missing values", "duplicates", "dataset", "eda", "dataframe", "clean"),
    "Statistics": ("t-test", "anova", "p-value", "correlation", "regression", "hypothesis", "confidence", "statistics", "ols"),
    "Visualization": ("plot", "chart", "graph", "histogram", "boxplot", "scatter", "matplotlib", "figure", "png"),
    "Machine Learning": ("classifier", "model", "train", "test split", "accuracy", "sklearn", "machine learning", "predict"),
    "Reporting": ("report", "pdf", "abstract", "conclusion", "references", "summary", "reportlab", "document"),
    "Research Automation": ("workflow", "metadata", "tracking", "task", "pipeline", "automation", "json"),
}


@dataclass(frozen=True)
class TaskAnalysis:
    """Structured output produced by analyzing a raw task dictionary."""

    task_id: str
    title: str
    declared_domain: str
    detected_domains: list[str]
    matched_keywords: dict[str, list[str]]
    input_requirements: list[str]
    expected_outputs: list[str]
    constraints: list[str]
    complexity: str
    requires_code_verification: bool
    requires_github_research: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _match_keywords(text: str) -> dict[str, list[str]]:
    """Find domain keywords present in combined task text."""
    lowered = text.lower()
    matches: dict[str, list[str]] = {}
    for domain, keywords in DOMAIN_KEYWORDS.items():
        found = [
            kw for kw in keywords if re.search(rf"\b{re.escape(kw)}\b", lowered)
        ]
        if found:
            matches[domain] = found
    return matches


def analyze_task(task: dict[str, object]) -> TaskAnalysis:
    """Analyze a task specification dictionary into structured metadata."""
    task_id = str(task.get("task_id", "UNKNOWN"))
    title = str(task.get("title", "Untitled Task"))
    declared_domain = str(task.get("domain", "General"))
    prompt = str(task.get("prompt", ""))
    inputs = [str(x) for x in task.get("inputs", [])]
    outputs = [str(x) for x in task.get("expected_outputs", [])]
    constraints = [str(x) for x in task.get("constraints", [])]

    combined_text = " ".join([title, declared_domain, prompt, " ".join(inputs), " ".join(outputs)])
    matched = _match_keywords(combined_text)

    detected = list(matched.keys())
    if declared_domain and declared_domain not in detected:
        detected.insert(0, declared_domain)

    # Heuristic complexity estimate based on domains, outputs, and constraints
    score = len(detected) + len(outputs) + len(constraints)
    if score >= 8:
        complexity = "High"
    elif score >= 5:
        complexity = "Medium"
    else:
        complexity = "Low"

    requires_code = any(
        token in combined_text.lower()
        for token in ("python", "script", "code", "function", "calculate", "model", "analyze", "csv", "test")
    )
    requires_github = bool(task.get("reference_repos")) or (
        "github" in combined_text.lower() or "repository" in combined_text.lower()
    )

    return TaskAnalysis(
        task_id=task_id,
        title=title,
        declared_domain=declared_domain,
        detected_domains=detected,
        matched_keywords=matched,
        input_requirements=inputs,
        expected_outputs=outputs,
        constraints=constraints,
        complexity=complexity,
        requires_code_verification=requires_code,
        requires_github_research=requires_github,
    )


def main() -> None:
    sample = {
        "task_id": "DEMO-TA-1",
        "title": "Calculate projectile range and export PDF summary",
        "domain": "Physics",
        "prompt": "Write a Python script to compute projectile velocity and range with unit checks.",
        "inputs": ["Initial speed (m/s)", "Launch angle (deg)"],
        "expected_outputs": ["Verified Python calculation", "Summary report"],
        "constraints": ["No extra packages", "Include unit checks"],
    }
    analysis = analyze_task(sample)
    print("=== Task Analyzer Self-Check ===")
    print(f"Task ID          : {analysis.task_id}")
    print(f"Detected domains : {analysis.detected_domains}")
    print(f"Complexity       : {analysis.complexity}")
    print(f"Code verification: {analysis.requires_code_verification}")


if __name__ == "__main__":
    main()
