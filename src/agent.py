"""The autonomous agent (level A, first version).

One goal -> a plan -> many steps (the LLM chooses a tool, we run it, we save
the result in the state) -> stop -> final answer.

The agent stops when: the goal is done, a limit is reached, or the model API fails.
"""

import json

from src.executor import execute_tool
from src.limits import check_limits, get_limit
from src.model_client import LLMError, complete
from src.planner import make_plan
from src.state import AgentState
from src.tool_schemas import TOOL_DEFINITIONS
from src.trace import Trace

MAX_GOAL_LENGTH = 500

SYSTEM_PROMPT = (
    "You are an autonomous assistant for university students. Answer in simple English.\n"
    "Work step by step. Use the tools to get real data. Never invent data.\n"
    "If a tool says the data does not exist, say so.\n"
    "When the goal is done, write the final answer and do not call more tools.\n"
    "To save a file, call the tool save_study_plan. The program asks the user for approval by itself,\n"
    "so never ask the user in text if you may save. Just call the tool.\n"
)


def _plan_text(plan):
    return "\n".join("{}. {}".format(number, step) for number, step in enumerate(plan, start=1))


def _fallback_answer(state):
    lines = ["I could not finish the goal (reason: {}).".format(state.stop_reason)]
    if state.facts:
        lines.append("This is what I found:")
        for fact in state.facts:
            lines.append("- {}({}): {}".format(fact["tool"], json.dumps(fact["arguments"]), json.dumps(fact["result"])))
    return "\n".join(lines)


def run_agent(goal, llm=complete, approve=None, trace=None, limits=None, functions=None):
    """Run the agent for one goal. Returns a dictionary with the result."""
    goal = (goal or "").strip()
    if not goal:
        raise ValueError("Please write a goal.")
    if len(goal) > MAX_GOAL_LENGTH:
        raise ValueError("The goal is too long (maximum {} characters).".format(MAX_GOAL_LENGTH))

    state = AgentState(goal=goal)
    trace = trace if trace is not None else Trace(goal)
    trace.log_trace("goal", goal=goal)

    state.plan = make_plan(goal, llm)
    trace.log_trace("plan", steps=state.plan)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "Plan:\n" + _plan_text(state.plan)},
        {"role": "user", "content": goal},
    ]

    stop_reason = None
    while stop_reason is None:
        stop_reason = check_limits(state, limits)
        if stop_reason:
            break
        state.steps_taken += 1
        try:
            response = llm(messages, TOOL_DEFINITIONS)
        except LLMError as error:
            state.add_error("llm", {}, "llm_error", str(error))
            trace.log_trace("error", where="llm", error=str(error))
            stop_reason = "llm_error"
            break

        if not response["tool_calls"]:
            state.final_answer = response["text"]
            stop_reason = "goal_completed"
            break

        messages.append(response["message"])
        failures = []
        for call in response["tool_calls"]:
            if state.tool_calls_made >= get_limit(limits, "max_tool_calls"):
                stop_reason = "max_tool_calls"
                break
            outcome = execute_tool(call["name"], call["arguments"], approve=approve, trace=trace, functions=functions)
            state.tool_calls_made += 1
            if outcome["ok"]:
                state.add_fact(call["name"], call["arguments"], outcome["result"])
            else:
                state.add_error(call["name"], call["arguments"], outcome["status"], outcome["error"])
                failures.append("{} failed: {}".format(call["name"], outcome["error"]))
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(outcome)})

        # Replanning: if something failed, ask for a new plan (a limited number of times).
        if failures and stop_reason is None and state.replans < get_limit(limits, "max_replans"):
            state.replans += 1
            state.plan = make_plan(goal, llm, errors=failures)
            trace.log_trace("replan", steps=state.plan, reason=failures)
            messages.append({"role": "system", "content": "The plan was changed after an error. New plan:\n" + _plan_text(state.plan)})

    state.stop_reason = stop_reason
    if stop_reason == "goal_completed":
        state.status = "completed"
    else:
        state.status = "partial" if state.facts else "failed"
    answer = state.final_answer or _fallback_answer(state)
    trace.log_trace("stop", reason=stop_reason, status=state.status, state=state.summary())
    return {
        "status": state.status,
        "stop_reason": stop_reason,
        "answer": answer,
        "state": state,
        "trace": trace.events,
    }
