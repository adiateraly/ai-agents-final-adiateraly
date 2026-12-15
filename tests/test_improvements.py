"""Tests added in week 16 after the evaluation (loop detection, demo, edge cases)."""

import json
import unittest

from src.agent import run_agent
from src.demo import run_demo
from tests.helpers import ScriptedLLM, text_response, tool_response

PLAN = text_response(json.dumps({"steps": ["Do the task"]}))


class ImprovementTests(unittest.TestCase):
    def test_same_call_again_and_again_is_stopped_early(self):
        same = tool_response(("get_course_info", {"course_id": "AI101"}))
        llm = ScriptedLLM([PLAN] + [same] * 8)
        result = run_agent("Loop", llm=llm)
        self.assertEqual(result["stop_reason"], "repeated_call")
        self.assertLess(result["state"].steps_taken, 8)  # before the step limit
        self.assertTrue(any(e["type"] == "loop_detected" for e in result["trace"]))

    def test_same_tool_with_different_arguments_is_not_a_loop(self):
        llm = ScriptedLLM([
            PLAN,
            tool_response(("get_course_info", {"course_id": "AI101"})),
            tool_response(("get_course_info", {"course_id": "ML201"})),
            tool_response(("get_course_info", {"course_id": "DB101"})),
            text_response("Done"),
        ])
        result = run_agent("Info about three courses", llm=llm)
        self.assertEqual(result["stop_reason"], "goal_completed")

    def test_complete_offline_demo_gives_a_verified_plan_in_order(self):
        result = run_demo()
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["verification"]["order_ok"])
        dates = [line[2:12] for line in result["answer"].splitlines()[1:]]
        self.assertEqual(dates, sorted(dates))
        self.assertEqual(len(dates), 4)

    def test_tool_with_empty_name_is_denied(self):
        llm = ScriptedLLM([PLAN, tool_response(("", {})), text_response("ok")])
        result = run_agent("Try an empty tool", llm=llm)
        self.assertEqual(result["state"].errors[0]["status"], "denied")

    def test_too_long_plan_text_is_rejected_by_validation(self):
        llm = ScriptedLLM([PLAN, tool_response(("save_study_plan", {"file_name": "p.md", "content": "x" * 6000})),
                           PLAN, text_response("ok")])  # the second PLAN is the new plan after the error
        result = run_agent("Save", llm=llm, approve=lambda text: True)
        self.assertEqual(result["state"].errors[0]["status"], "invalid_args")

    def test_unknown_student_is_reported_not_invented(self):
        llm = ScriptedLLM([
            PLAN,
            tool_response(("get_student_courses", {"student_id": "S999"})),
            text_response(json.dumps({"steps": ["Tell the user"]})),
            text_response("Student S999 was not found."),
        ])
        result = run_agent("Courses of S999", llm=llm)
        self.assertEqual(result["state"].errors[0]["error"], "Student not found")
        self.assertEqual(result["state"].facts, [])


if __name__ == "__main__":
    unittest.main()
