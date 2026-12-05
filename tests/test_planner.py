import json
import unittest

from src.model_client import LLMError
from src.planner import DEFAULT_PLAN, make_plan, validate_plan
from src.structured import StructuredOutputError
from tests.helpers import ScriptedLLM, text_response


class PlannerTests(unittest.TestCase):
    def test_valid_plan_is_used(self):
        llm = ScriptedLLM([text_response(json.dumps({"steps": ["Get courses", "Get deadlines", "Write plan"]}))])
        self.assertEqual(make_plan("goal", llm), ["Get courses", "Get deadlines", "Write plan"])

    def test_invalid_plan_falls_back_to_the_default_plan(self):
        llm = ScriptedLLM([text_response("I will just do it.")])
        self.assertEqual(make_plan("goal", llm), DEFAULT_PLAN)

    def test_api_error_falls_back_to_the_default_plan(self):
        llm = ScriptedLLM([LLMError("API down")])
        self.assertEqual(make_plan("goal", llm), DEFAULT_PLAN)

    def test_plan_with_too_many_or_empty_steps_is_rejected(self):
        with self.assertRaises(StructuredOutputError):
            validate_plan({"steps": ["x"] * 20})
        with self.assertRaises(StructuredOutputError):
            validate_plan({"steps": [""]})

    def test_errors_are_given_to_the_model_when_replanning(self):
        llm = ScriptedLLM([text_response(json.dumps({"steps": ["Try another way"]}))])
        make_plan("goal", llm, errors=["get_course_info failed: Course not found"])
        self.assertIn("Course not found", llm.calls[0]["messages"][1]["content"])


if __name__ == "__main__":
    unittest.main()
