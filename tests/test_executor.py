import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src import tools
from src.executor import MAX_TOOL_RETRIES, execute_tool
from src.trace import Trace


class ExecutorTests(unittest.TestCase):
    def test_valid_call_runs_the_tool(self):
        outcome = execute_tool("get_course_info", {"course_id": "AI101"})
        self.assertTrue(outcome["ok"])
        self.assertEqual(outcome["result"]["exam_date"], "2026-12-15")

    def test_invalid_arguments_are_rejected_before_the_tool_runs(self):
        spy = mock.Mock()
        outcome = execute_tool("get_course_info", {"course_id": "bad id"}, functions={"get_course_info": spy})
        self.assertEqual(outcome["status"], "invalid_args")
        spy.assert_not_called()

    def test_unknown_tool_is_denied(self):
        outcome = execute_tool("delete_files", {"path": "/"})
        self.assertEqual(outcome["status"], "denied")

    def test_missing_data_is_a_tool_error_not_a_crash(self):
        outcome = execute_tool("get_course_info", {"course_id": "CS999"})
        self.assertFalse(outcome["ok"])
        self.assertEqual(outcome["status"], "tool_error")
        self.assertEqual(outcome["error"], "Course not found")

    def test_save_without_approval_does_not_write_a_file(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(tools, "OUTPUT_DIR", Path(folder)):
            outcome = execute_tool("save_study_plan", {"file_name": "plan.md", "content": "Plan"})
            self.assertEqual(outcome["status"], "approval_declined")
            self.assertFalse((Path(folder) / "plan.md").exists())

    def test_save_with_approval_writes_and_checks_the_file(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(tools, "OUTPUT_DIR", Path(folder)):
            outcome = execute_tool("save_study_plan", {"file_name": "plan.md", "content": "Plan"},
                                   approve=lambda text: True)
            self.assertTrue(outcome["ok"])
            self.assertEqual((Path(folder) / "plan.md").read_text(), "Plan")

    def test_path_tricks_in_file_name_are_rejected(self):
        for name in ("../secret.md", "/etc/passwd", "a/b.md", "plan.exe"):
            outcome = execute_tool("save_study_plan", {"file_name": name, "content": "x"}, approve=lambda text: True)
            self.assertEqual(outcome["status"], "invalid_args", name)

    def test_temporary_error_is_retried_then_reported(self):
        failing = mock.Mock(side_effect=TimeoutError("slow"))
        outcome = execute_tool("get_course_info", {"course_id": "AI101"}, functions={"get_course_info": failing})
        self.assertEqual(outcome["status"], "tool_failed")
        self.assertEqual(failing.call_count, MAX_TOOL_RETRIES + 1)

    def test_bad_tool_output_is_rejected(self):
        broken = lambda course_id: {"title": "", "credits": 5, "exam_date": "2026-12-15"}
        outcome = execute_tool("get_course_info", {"course_id": "AI101"}, functions={"get_course_info": broken})
        self.assertEqual(outcome["status"], "invalid_output")

    def test_every_call_is_written_to_the_trace(self):
        trace = Trace("test")
        execute_tool("get_course_info", {"course_id": "AI101"}, trace=trace)
        execute_tool("delete_files", {}, trace=trace)
        self.assertEqual([e["status"] for e in trace.events], ["ok", "denied"])
        self.assertEqual(trace.events[0]["arguments"], {"course_id": "AI101"})


if __name__ == "__main__":
    unittest.main()
