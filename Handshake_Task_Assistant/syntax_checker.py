"""Python syntax checker using standard library `ast` and `py_compile`.

No external packages or APIs required. Detects syntax errors with exact
line numbers, column offsets, and error messages.
"""

import ast
from pathlib import Path
import py_compile


def check_code_string(source: str, label: str = "<memory>") -> dict[str, object]:
    """Parse Python source code in memory and report syntax status."""
    try:
        ast.parse(source, filename=label)
        return {
            "target": label,
            "check_type": "automated",
            "passed": True,
            "error_type": None,
            "line": None,
            "column": None,
            "message": "Syntax OK",
        }
    except SyntaxError as exc:
        return {
            "target": label,
            "check_type": "automated",
            "passed": False,
            "error_type": type(exc).__name__,
            "line": exc.lineno,
            "column": exc.offset,
            "message": str(exc.msg),
        }


def check_python_file(file_path: str | Path) -> dict[str, object]:
    """Validate syntax of a single Python file using ast.parse and py_compile."""
    path = Path(file_path)
    if not path.exists():
        return {
            "target": str(path),
            "check_type": "automated",
            "passed": False,
            "error_type": "FileNotFoundError",
            "line": None,
            "column": None,
            "message": f"File not found: {path}",
        }

    try:
        source = path.read_text(encoding="utf-8")
    except OSError as exc:
        return {
            "target": str(path),
            "check_type": "automated",
            "passed": False,
            "error_type": type(exc).__name__,
            "line": None,
            "column": None,
            "message": str(exc),
        }

    ast_result = check_code_string(source, label=str(path))
    if not ast_result["passed"]:
        return ast_result

    # Also compile to catch compiler-level syntax issues (e.g., invalid return/yield placement)
    try:
        py_compile.compile(str(path), doraise=True)
    except py_compile.PyCompileError as exc:
        return {
            "target": str(path),
            "check_type": "automated",
            "passed": False,
            "error_type": "PyCompileError",
            "line": None,
            "column": None,
            "message": str(exc.msg),
        }

    return ast_result


def check_directory(directory: str | Path, recursive: bool = False) -> dict[str, object]:
    """Check syntax across all .py files in a directory."""
    root = Path(directory)
    pattern = "**/*.py" if recursive else "*.py"
    py_files = sorted(root.glob(pattern))
    results = [check_python_file(f) for f in py_files]
    passed = sum(1 for r in results if r["passed"])
    failed = len(results) - passed

    return {
        "directory": str(root),
        "check_type": "automated",
        "total_files": len(results),
        "passed": passed,
        "failed": failed,
        "all_passed": failed == 0,
        "results": results,
    }


def main() -> None:
    """Offline self-check demonstrating valid and intentionally invalid syntax."""
    valid_check = check_code_string("def add(a, b):\n    return a + b\n", label="valid_demo.py")
    invalid_check = check_code_string(
        "def broken(x)\n    return x * 2\n", label="broken_demo.py"
    )
    print("=== Syntax Checker Self-Check ===")
    print(f"Valid snippet   : passed={valid_check['passed']} ({valid_check['message']})")
    print(
        f"Invalid snippet : passed={invalid_check['passed']} "
        f"(line {invalid_check['line']}, {invalid_check['error_type']}: {invalid_check['message']})"
    )


if __name__ == "__main__":
    main()
