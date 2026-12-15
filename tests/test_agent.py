import json
import unittest

from src.model_client import LLMError
from src.agent import run_agent
from tests.helpers import ScriptedLLM, text_response, tool_response

PLAN = text_response(json.dumps({"steps": ["Get courses", "Get deadlines", "Write the plan"]}))


class AgentTests(unittest.TestCase):
    def test_multi_step_goal_uses_results_of_earlier_steps(self):
        llm = ScriptedLLM([
            PLAN,
            tool_response(("get_student_courses", {"student_id": "S001"})),
            tool_response(("get_course_deadlines", {"course_id": "AI101"}), ("get_course_deadlines", {"course_id": "ML201"})),
            text_response("Plan: 2026-12-10, 2026-12-12, 2026-12-15, 2026-12-18"),
        ])
        result = run_agent("Find all deadlines for student S001 and make a study plan", llm=llm)
        state = result["state"]
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["stop_reason"], "goal_completed")
        self.assertEqual([f["tool"] for f in state.facts],
                         ["get_student_courses", "get_course_deadlines", "get_course_deadlines"])
        self.assertEqual(state.tool_calls_made, 3)
        self.assertEqual(state.steps_taken, 3)

    def test_simple_question_needs_no_tools(self):
        llm = ScriptedLLM([PLAN, text_response("I can help with courses.")])
        result = run_agent("Hello", llm=llm)
        self.assertEqual(result["state"].tool_calls_made, 0)
        self.assertEqual(result["stop_reason"], "goal_completed")
        self.assertEqual(result["status"], "unverified")  # no data, so nothing to check

    def test_plan_is_changed_after_a_failed_tool_call(self):
        llm = ScriptedLLM([
            PLAN,
            tool_response(("get_course_info", {"course_id": "CS999"})),
            text_response(json.dumps({"steps": ["Tell the user the course does not exist"]})),
            text_response("Course CS999 does not exist."),
        ])
        result = run_agent("Exam date of CS999?", llm=llm)
        state = result["state"]
        self.assertEqual(state.replans, 1)
        self.assertEqual(state.plan, ["Tell the user the course does not exist"])
        self.assertEqual(state.errors[0]["error"], "Course not found")
        self.assertEqual(result["stop_reason"], "goal_completed")

    def test_agent_stops_at_the_step_limit(self):
        steps = [tool_response(("get_course_info", {"course_id": course})) for course in ("AI101", "ML201", "DB101")]
        llm = ScriptedLLM([PLAN] + steps * 2)
        result = run_agent("Many steps", llm=llm, limits={"max_steps": 3})
        self.assertEqual(result["stop_reason"], "max_steps")
        self.assertEqual(result["state"].steps_taken, 3)
        self.assertEqual(result["status"], "partial")
        self.assertIn("could not finish", result["answer"])

    def test_model_api_failure_ends_the_run_cleanly(self):
        llm = ScriptedLLM([PLAN, LLMError("API down")])
        result = run_agent("Hello", llm=llm)
        self.assertEqual(result["stop_reason"], "llm_error")
        self.assertEqual(result["status"], "failed")

    def test_bad_goals_are_rejected(self):
        with self.assertRaises(ValueError):
            run_agent("   ", llm=ScriptedLLM([]))
        with self.assertRaises(ValueError):
            run_agent("x" * 1000, llm=ScriptedLLM([]))

    def test_trace_has_goal_plan_tools_and_stop_reason(self):
        llm = ScriptedLLM([PLAN, tool_response(("get_student_courses", {"student_id": "S001"})), text_response("Done")])
        result = run_agent("Courses of S001", llm=llm)
        types = [event["type"] for event in result["trace"]]
        self.assertEqual(types, ["goal", "plan", "tool_call", "state", "verify", "stop"])
        self.assertEqual(result["trace"][-1]["reason"], "goal_completed")


if __name__ == "__main__":
    unittest.main()
