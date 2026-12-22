
"""Failure Analyzer for Handshake Task Assistant Phase 2."""

from __future__ import annotations


FAILURE_CATEGORIES = {
    "syntax",
    "calculation",
    "scientific_logic",
    "unit_mismatch",
    "test_failure",
    "timeout",
    "infrastructure_failure",
    "missing_verifier_result",
    "other",
}


def classify_failure(
    error_message: str = "",
    verifier_result: dict | None = None,
    failure_type: str | None = None,
) -> dict:
    """Classify an attempt failure using verifier evidence."""

    message = error_message.lower().strip()
    verifier = verifier_result or {}

    if failure_type is not None:
        if failure_type not in FAILURE_CATEGORIES:
            raise ValueError(f"Unknown failure category: {failure_type}")
        category = failure_type
        confidence = "explicit"
        reason = "Category supplied by the caller."

    elif verifier.get("result_available") is False:
        category = "missing_verifier_result"
        confidence = "high"
        reason = "Verifier did not return a result."

    elif any(term in message for term in (
        "timeout", "timed out", "time limit exceeded"
    )):
        category = "timeout"
        confidence = "high"
        reason = "Execution exceeded its allowed time."

    elif any(term in message for term in (
        "connection error", "network unavailable",
        "service unavailable", "infrastructure error",
        "environment failure"
    )):
        category = "infrastructure_failure"
        confidence = "high"
        reason = "Execution environment or infrastructure failed."

    elif any(term in message for term in (
        "syntaxerror", "indentationerror", "invalid syntax"
    )):
        category = "syntax"
        confidence = "high"
        reason = "Python syntax or indentation issue detected."

    elif any(term in message for term in (
        "unit mismatch", "incompatible units",
        "dimension mismatch", "dimensional analysis"
    )):
        category = "unit_mismatch"
        confidence = "high"
        reason = "Physical units or dimensions are inconsistent."

    elif any(term in message for term in (
        "assertionerror", "test failed", "test_failure",
        "unittest failure"
    )):
        category = "test_failure"
        confidence = "high"
        reason = "Automated test reported a failure."

    elif any(term in message for term in (
        "incorrect calculation", "wrong numerical result",
        "calculation error", "arithmetic error"
    )):
        category = "calculation"
        confidence = "medium"
        reason = "Numerical calculation issue detected."

    elif any(term in message for term in (
        "scientific logic", "invalid assumption",
        "physical law violation", "incorrect model"
    )):
        category = "scientific_logic"
        confidence = "medium"
        reason = "Possible scientific reasoning or model issue."

    else:
        category = "other"
        confidence = "low"
        reason = "Insufficient evidence for a more specific category."

    return {
        "failure_type": category,
        "confidence": confidence,
        "reason": reason,
        "original_error": error_message,
        "verifier_result": verifier,
        "manual_review_required": category in {
            "scientific_logic",
            "calculation",
            "unit_mismatch",
            "other",
        },
    }


def analyze_attempt(attempt: dict) -> dict:
    """Analyze an individual attempt record."""

    if not isinstance(attempt, dict):
        raise ValueError("attempt must be a dictionary")

    status = attempt.get("status")

    if status == "PASS":
        return {
            "failure_type": None,
            "confidence": "not_applicable",
            "reason": "Attempt passed verification.",
            "manual_review_required": False,
        }

    if status == "NO_VERIFIER_RESULT":
        return classify_failure(
            failure_type="missing_verifier_result"
        )

    if status != "FAIL":
        raise ValueError("Attempt must have PASS, FAIL or NO_VERIFIER_RESULT status")

    return classify_failure(
        error_message=attempt.get("failure_reason", ""),
        verifier_result=attempt.get("verifier_result"),
        failure_type=attempt.get("failure_type"),
    )
