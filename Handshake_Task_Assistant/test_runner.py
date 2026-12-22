"""Automated test runner using Python's built-in `unittest` module.

Explicitly designed to require zero third-party packages. Reports whether
pytest is installed for awareness, while executing suites with `unittest`.
"""

import importlib.util
import io
from pathlib import Path
import unittest


def is_pytest_available() -> bool:
    """Check whether pytest is installed (informational only; unittest is used)."""
    return importlib.util.find_spec("pytest") is not None


def run_unittest_directory(
    start_dir: str | Path, pattern: str = "test_*.py"
) -> dict[str, object]:
    """Discover and execute unittest test files inside `start_dir`."""
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(start_dir), pattern=pattern)
    return _execute_suite(suite, source=f"{start_dir} ({pattern})")


def run_unittest_case(test_case_cls: type[unittest.TestCase]) -> dict[str, object]:
    """Execute a single unittest.TestCase class and return structured results."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(test_case_cls)
    return _execute_suite(suite, source=test_case_cls.__name__)


def _execute_suite(suite: unittest.TestSuite, source: str) -> dict[str, object]:
    """Run a TestSuite capturing output into an in-memory buffer."""
    stream = io.StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=2)
    result = runner.run(suite)

    failures = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)
    passed = result.testsRun - failures - errors - skipped

    return {
        "source": source,
        "runner": "unittest",
        "pytest_installed": is_pytest_available(),
        "check_type": "automated",
        "tests_run": result.testsRun,
        "passed": passed,
        "failed": failures,
        "errors": errors,
        "skipped": skipped,
        "all_passed": result.wasSuccessful(),
        "failure_details": [
            {"test": str(test), "traceback": tb} for test, tb in result.failures
        ],
        "error_details": [
            {"test": str(test), "traceback": tb} for test, tb in result.errors
        ],
        "raw_output": stream.getvalue(),
    }


class _SelfCheckTests(unittest.TestCase):
    """Minimal built-in unit tests used when running test_runner.py directly."""

    def test_addition(self) -> None:
        self.assertEqual(2 + 3, 5)

    def test_division_precision(self) -> None:
        self.assertAlmostEqual(1.0 / 4.0, 0.25, places=6)


def main() -> None:
    report = run_unittest_case(_SelfCheckTests)
    print("=== Test Runner Self-Check ===")
    print(f"Runner           : {report['runner']} (pytest installed: {report['pytest_installed']})")
    print(
        f"Tests run        : {report['tests_run']} | passed={report['passed']} "
        f"| failed={report['failed']} | errors={report['errors']} | skipped={report['skipped']}"
    )
    print(f"All passed       : {report['all_passed']}")


if __name__ == "__main__":
    main()
