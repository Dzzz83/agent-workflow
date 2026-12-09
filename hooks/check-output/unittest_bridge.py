"""Run the standard unittest CLI with buffered tests and a structured result."""

import json
import os
from pathlib import Path
import sys
import unittest


class RecordingRunner(unittest.TextTestRunner):
    report_path = None

    def __init__(self, *args, **kwargs):
        # Keep CLI buffering options available while buffering by default.
        # Passing buffer=True to unittest.main disables its -b/--buffer parser.
        kwargs["buffer"] = True
        super().__init__(*args, **kwargs)

    def run(self, test):
        result = super().run(test)
        report = {
            "tests_run": result.testsRun,
            "successful": result.wasSuccessful(),
            "failures": [(str(test), text) for test, text in result.failures],
            "errors": [(str(test), text) for test, text in result.errors],
            "skipped": [(str(test), reason) for test, reason in result.skipped],
            "expected_failures": len(result.expectedFailures),
            "unexpected_successes": [str(test) for test in result.unexpectedSuccesses],
        }
        self.report_path.write_text(json.dumps(report))
        return result


if __name__ == "__main__":
    RecordingRunner.report_path = Path(sys.argv[1])
    # Restore the import path used by `python -m unittest` instead of this script's directory.
    sys.path[0] = os.getcwd()
    unittest.main(
        module=None,
        argv=["python -m unittest", *sys.argv[2:]],
        testRunner=RecordingRunner,
    )
