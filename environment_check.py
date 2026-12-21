"""Check Python version and verify core scientific package imports."""

import importlib
import sys

PACKAGES = [
    ("NumPy", "numpy"),
    ("Pandas", "pandas"),
    ("SciPy", "scipy"),
    ("SymPy", "sympy"),
    ("Matplotlib", "matplotlib"),
    ("Scikit-learn", "sklearn"),
]


def main() -> int:
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}")
    print("-" * 60)

    passed = 0
    for display_name, module_name in PACKAGES:
        try:
            module = importlib.import_module(module_name)
            version = getattr(module, "__version__", "unknown")
            print(f"[OK] {display_name:<14} ({module_name}) - version {version}")
            passed += 1
        except Exception as exc:
            print(f"[FAIL] {display_name:<12} ({module_name}) - {type(exc).__name__}: {exc}")

    print("-" * 60)
    total = len(PACKAGES)
    print(f"Summary: {passed}/{total} packages imported successfully.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
