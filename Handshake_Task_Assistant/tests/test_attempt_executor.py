
"""Tests for the Phase 2 AttemptExecutor."""

import unittest

from Handshake_Task_Assistant.phase2.attempt_executor import AttemptExecutor


class TestAttemptExecutor(unittest.TestCase):

    def setUp(self):
        self.executor = AttemptExecutor(timeout_seconds=2)

    def test_successful_execution(self):
        result = self.executor.execute("print(2 + 3)")

        self.assertEqual(result["execution_status"], "EXECUTED")
        self.assertEqual(result["return_code"], 0)
        self.assertEqual(result["stdout"].strip(), "5")
        self.assertFalse(result["timed_out"])
        self.assertIsNone(result["verifier_result"])

    def test_python_error(self):
        result = self.executor.execute("raise ValueError('test error')")

        self.assertEqual(result["execution_status"], "ERROR")
        self.assertNotEqual(result["return_code"], 0)
        self.assertIn("ValueError", result["stderr"])

    def test_timeout(self):
        result = AttemptExecutor(timeout_seconds=1).execute(
            "import time\ntime.sleep(3)"
        )

        self.assertEqual(result["execution_status"], "TIMEOUT")
        self.assertTrue(result["timed_out"])

    def test_empty_source_rejected(self):
        with self.assertRaises(ValueError):
            self.executor.execute("")

    def test_non_string_source_rejected(self):
        with self.assertRaises(TypeError):
            self.executor.execute(123)

    def test_invalid_timeout_rejected(self):
        with self.assertRaises(ValueError):
            AttemptExecutor(timeout_seconds=0)

    def test_boolean_timeout_rejected(self):
        with self.assertRaises(TypeError):
            AttemptExecutor(timeout_seconds=True)

    def test_execution_duration_recorded(self):
        result = self.executor.execute("print('hello')")

        self.assertGreaterEqual(result["duration_seconds"], 0)

    def test_verifier_is_not_automatically_passed(self):
        result = self.executor.execute("print(10)")

        self.assertIsNone(result["verifier_result"])


if __name__ == "__main__":
    unittest.main()
