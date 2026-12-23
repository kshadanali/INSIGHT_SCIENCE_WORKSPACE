
"""Controlled execution layer for Phase 2 AI attempts."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import time
from pathlib import Path


class AttemptExecutor:
    """Execute generated Python solutions with a timeout."""

    def __init__(self, timeout_seconds: int = 10):
        if not isinstance(timeout_seconds, int) or isinstance(timeout_seconds, bool):
            raise TypeError("timeout_seconds must be an integer.")

        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive.")

        self.timeout_seconds = timeout_seconds

    def execute(self, source_code: str) -> dict:
        """Execute Python source and return structured execution results."""

        if not isinstance(source_code, str):
            raise TypeError("source_code must be a string.")

        if not source_code.strip():
            raise ValueError("source_code cannot be empty.")

        start_time = time.perf_counter()

        with tempfile.TemporaryDirectory(prefix="handshake_attempt_") as temp_dir:
            script_path = Path(temp_dir) / "attempt_solution.py"
            script_path.write_text(source_code, encoding="utf-8")

            try:
                completed = subprocess.run(
                    [sys.executable, "-I", str(script_path)],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_seconds,
                    cwd=temp_dir,
                    check=False,
                )

                duration = time.perf_counter() - start_time

                return {
                    "execution_status": (
                        "EXECUTED" if completed.returncode == 0 else "ERROR"
                    ),
                    "return_code": completed.returncode,
                    "stdout": completed.stdout,
                    "stderr": completed.stderr,
                    "duration_seconds": round(duration, 6),
                    "timed_out": False,
                    "verifier_result": None,
                }

            except subprocess.TimeoutExpired as exc:
                duration = time.perf_counter() - start_time

                return {
                    "execution_status": "TIMEOUT",
                    "return_code": None,
                    "stdout": exc.stdout or "",
                    "stderr": exc.stderr or "",
                    "duration_seconds": round(duration, 6),
                    "timed_out": True,
                    "verifier_result": None,
                }

            except OSError as exc:
                duration = time.perf_counter() - start_time

                return {
                    "execution_status": "INFRASTRUCTURE_ERROR",
                    "return_code": None,
                    "stdout": "",
                    "stderr": str(exc),
                    "duration_seconds": round(duration, 6),
                    "timed_out": False,
                    "verifier_result": None,
                }
