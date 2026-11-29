"""Tool-using assistant (level C): the LLM chooses tools, we run them.

Flow:  question -> LLM -> tool call -> run tool -> result to LLM -> answer
"""

import json

from src.executor import execute_tool
from src.model_client import complete
from src.tool_schemas import TOOL_DEFINITIONS
from src.trace import Trace

SYSTEM_PROMPT = (
    "You are a helpful assistant for university students. Answer in simple English. "
    "Use the tools to get real data about students and courses. Never invent data. "
    "If a tool says the data does not exist, tell the user. "
    "If no tool is needed, answer directly."
)


def answer_with_tools(question, llm=complete, approve=None, trace=None, max_rounds=5):
    """Answer a question. The LLM may call tools. Returns a dictionary."""
    question = (question or "").strip()
    if not question:
        raise ValueError("Please write a question.")
    trace = trace if trace is not None else Trace(question)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    tool_results = []
    for _ in range(max_rounds):
        response = llm(messages, TOOL_DEFINITIONS)
        if not response["tool_calls"]:
            return {"answer": response["text"], "stopped": "answered", "tool_results": tool_results, "trace": trace.events}
        messages.append(response["message"])
        for call in response["tool_calls"]:
            outcome = execute_tool(call["name"], call["arguments"], approve=approve, trace=trace)
            tool_results.append({"tool": call["name"], "arguments": call["arguments"], "outcome": outcome})
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(outcome)})
    return {
        "answer": "I could not finish. I used too many tool rounds.",
        "stopped": "max_rounds",
        "tool_results": tool_results,
        "trace": trace.events,
    }
