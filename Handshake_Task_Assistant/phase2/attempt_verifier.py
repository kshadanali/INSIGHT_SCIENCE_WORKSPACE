
"""Verification layer for individual Phase 2 execution attempts."""

from __future__ import annotations


def verify_execution(
    execution_result: dict,
    expected_output: str | None = None,
) -> dict:
    """Verify execution output against an explicitly supplied expected output."""

    if not isinstance(execution_result, dict):
        raise TypeError("execution_result must be a dictionary.")

    execution_status = execution_result.get("execution_status")

    base_result = {
        "status": "NO_VERIFIER_RESULT",
        "verifier_result": None,
        "failure_type": None,
        "failure_reason": "",
        "expected": expected_output,
        "actual": execution_result.get("stdout", ""),
        "score": None,
    }

    if execution_status == "TIMEOUT":
        base_result.update({
            "status": "FAIL",
            "failure_type": "timeout",
            "failure_reason": "Execution exceeded the configured time limit.",
        })
        return base_result

    if execution_status == "INFRASTRUCTURE_ERROR":
        base_result.update({
            "status": "FAIL",
            "failure_type": "infrastructure_failure",
            "failure_reason": execution_result.get("stderr", "Execution infrastructure error."),
        })
        return base_result

    if execution_status == "ERROR":
        error_text = str(execution_result.get("stderr", ""))

        if "SyntaxError" in error_text or "IndentationError" in error_text:
            failure_type = "syntax"
        else:
            failure_type = "test_failure"

        base_result.update({
            "status": "FAIL",
            "failure_type": failure_type,
            "failure_reason": error_text or "Python execution failed.",
        })
        return base_result

    if execution_status != "EXECUTED":
        base_result.update({
            "failure_type": "missing_verifier_result",
            "failure_reason": "Execution status is missing or unrecognized.",
        })
        return base_result

    if expected_output is None:
        base_result.update({
            "failure_type": "missing_verifier_result",
            "failure_reason": "Expected output was not supplied; correctness cannot be confirmed.",
        })
        return base_result

    if not isinstance(expected_output, str):
        raise TypeError("expected_output must be a string or None.")

    actual_output = str(execution_result.get("stdout", "")).strip()
    expected = expected_output.strip()

    if actual_output == expected:
        base_result.update({
            "status": "PASS",
            "verifier_result": True,
            "failure_type": None,
            "failure_reason": "",
            "score": 1.0,
        })
    else:
        base_result.update({
            "status": "FAIL",
            "verifier_result": False,
            "failure_type": "calculation",
            "failure_reason": "Actual output does not match expected output.",
            "score": 0.0,
        })

    return base_result
