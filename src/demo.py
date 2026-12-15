"""Offline demo with a FAKE model (no API key, no internet).

This is NOT an LLM. It follows a fixed script so we can show how the agent
loop, the state, the tools and the trace work. Real runs use `python main.py agent "..."`.
"""

import json

from src.agent import run_agent
from src.trace import Trace

DEMO_GOAL = "Find all deadlines for student S001 and generate a chronological study plan."


def _tool_results(messages):
    """Read the results of tools from the conversation (they are inside the tool messages)."""
    results = []
    for message in messages:
        if message.get("role") == "tool":
            content = message["content"]
            results.append(json.loads(content[content.index("{"):content.rindex("}") + 1]))
    return results


class OfflineDemoModel:
    """A fake model that behaves like a good agent for the demo goal."""

    def __init__(self):
        self.step = 0

    def _call(self, call_id, name, arguments):
        return {"id": call_id, "name": name, "arguments": arguments}

    def _tool_response(self, calls):
        raw = [{"id": c["id"], "type": "function", "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])}} for c in calls]
        return {"text": "", "tool_calls": calls, "message": {"role": "assistant", "content": None, "tool_calls": raw}}

    def __call__(self, messages, tools=None):
        if tools is None:  # the planner asks for a plan
            return {"text": json.dumps({"steps": ["Get the courses of the student", "Get the deadlines of each course",
                                                  "Sort the dates and write the plan"]}), "tool_calls": [], "message": {}}
        self.step += 1
        results = _tool_results(messages)
        if self.step == 1:
            return self._tool_response([self._call("call_1", "get_student_courses", {"student_id": "S001"})])
        if self.step == 2:
            courses = results[0]["result"]
            return self._tool_response([self._call("call_{}".format(i + 2), "get_course_deadlines", {"course_id": c})
                                        for i, c in enumerate(courses)])
        items = []
        for outcome, course in zip(results[1:], ["AI101", "ML201"]):
            items += [(d["date"], course, d["title"]) for d in outcome["result"]]
        lines = ["Study plan (in date order):"] + ["- {}: {} - {}".format(d, c, t) for d, c, t in sorted(items)]
        return {"text": "\n".join(lines), "tool_calls": [], "message": {"role": "assistant", "content": "\n".join(lines)}}


def run_demo():
    """Run the demo goal and return the agent result."""
    return run_agent(DEMO_GOAL, llm=OfflineDemoModel(), trace=Trace(DEMO_GOAL))
