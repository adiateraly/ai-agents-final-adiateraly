"""Run all tests and write the results to reports/evaluation-results.md.

Run:  python run_evaluation.py
"""

import platform
import sys
import unittest
from datetime import datetime
from pathlib import Path


class CollectingResult(unittest.TextTestResult):
    """A test result that remembers the outcome of every test."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rows = []

    def _add(self, test, outcome):
        doc = (test.shortDescription() or "").strip()
        self.rows.append((test.id(), outcome, doc))

    def addSuccess(self, test):
        super().addSuccess(test)
        self._add(test, "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._add(test, "FAIL")

    def addError(self, test, err):
        super().addError(test, err)
        self._add(test, "ERROR")


def main():
    suite = unittest.defaultTestLoader.discover(".")
    runner = unittest.TextTestRunner(resultclass=CollectingResult, verbosity=1)
    result = runner.run(suite)
    passed = sum(1 for _, outcome, _ in result.rows if outcome == "PASS")
    lines = [
        "# Test Results (automatic)",
        "",
        "- Date: {}".format(datetime.now().strftime("%Y-%m-%d %H:%M")),
        "- Python: {} on {}".format(platform.python_version(), platform.system()),
        "- Model: fake model (ScriptedLLM) and fake API. No real LLM is used in these tests.",
        "- Result: {} of {} tests passed".format(passed, len(result.rows)),
        "",
        "| Test | Result |",
        "|---|---|",
    ]
    for test_id, outcome, _ in sorted(result.rows):
        lines.append("| {} | {} |".format(test_id.replace("tests.", ""), outcome))
    Path("reports").mkdir(exist_ok=True)
    Path("reports/evaluation-results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Saved reports/evaluation-results.md")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
