import json
import unittest

from src.tool_agent import answer_with_tools
from src.trace import Trace
from tests.helpers import ScriptedLLM, text_response, tool_response


class ToolAgentTests(unittest.TestCase):
    def test_model_chooses_a_tool_and_answer_uses_the_real_result(self):
        llm = ScriptedLLM([
            tool_response(("get_course_info", {"course_id": "AI101"})),
            text_response("The AI101 exam is on 2026-12-15."),
        ])
        result = answer_with_tools("When is the AI101 exam?", llm=llm)
        self.assertEqual(result["stopped"], "answered")
        self.assertIn("2026-12-15", result["answer"])
        # The tool result was sent back to the model as a tool message.
        tool_message = llm.calls[1]["messages"][-1]
        self.assertEqual(tool_message["role"], "tool")
        self.assertIn("2026-12-15", tool_message["content"])

    def test_question_without_tools(self):
        llm = ScriptedLLM([text_response("I can help with courses and deadlines.")])
        result = answer_with_tools("Hello, what can you do?", llm=llm)
        self.assertEqual(result["tool_results"], [])

    def test_unknown_course_error_goes_back_to_the_model(self):
        llm = ScriptedLLM([
            tool_response(("get_course_info", {"course_id": "CS999"})),
            text_response("I could not find course CS999."),
        ])
        result = answer_with_tools("Exam date for CS999?", llm=llm)
        content = llm.calls[1]["messages"][-1]["content"]
        outcome = json.loads(content[content.index("{"):content.rindex("}") + 1])
        self.assertEqual(outcome["error"], "Course not found")
        self.assertIn("could not find", result["answer"])

    def test_model_asks_for_a_tool_with_bad_arguments(self):
        llm = ScriptedLLM([
            tool_response(("get_course_info", {"course_id": 123})),
            text_response("Sorry, I need a valid course ID."),
        ])
        result = answer_with_tools("Info about 123", llm=llm)
        self.assertEqual(result["tool_results"][0]["outcome"]["status"], "invalid_args")

    def test_tools_are_shown_to_the_model(self):
        llm = ScriptedLLM([text_response("Hi")])
        answer_with_tools("Hi", llm=llm)
        names = [t["function"]["name"] for t in llm.calls[0]["tools"]]
        self.assertIn("get_course_deadlines", names)

    def test_too_many_rounds_stop_the_loop(self):
        llm = ScriptedLLM([tool_response(("get_course_info", {"course_id": "AI101"}))] * 3)
        result = answer_with_tools("Loop", llm=llm, max_rounds=3)
        self.assertEqual(result["stopped"], "max_rounds")

    def test_empty_question_is_rejected(self):
        with self.assertRaises(ValueError):
            answer_with_tools("   ", llm=ScriptedLLM([]))

    def test_trace_has_the_tool_call(self):
        trace = Trace("q")
        llm = ScriptedLLM([tool_response(("get_student_courses", {"student_id": "S001"})), text_response("ok")])
        answer_with_tools("Courses of S001?", llm=llm, trace=trace)
        self.assertEqual(trace.events[0]["tool"], "get_student_courses")


if __name__ == "__main__":
    unittest.main()
