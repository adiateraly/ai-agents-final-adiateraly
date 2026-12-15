"""Academic Planner Agent - command line.

Commands:
    python main.py "your question"      ask the LLM (same as: ask)
    python main.py ask "your question"  ask the LLM
    python main.py course AI101         LLM summary of a course (checked JSON)
    python main.py chat "question"      the LLM chooses and uses tools
    python main.py agent "goal"         the agent works in many steps (plan, tools, state)
    python main.py demo                 offline demo with a FAKE model (no API key needed)
    python main.py data S001            show the fake data (no LLM, no key)
    python main.py data AI101
"""

import json
import sys
from datetime import datetime

from src import tools
from src.agent import run_agent
from src.approval import ask_approval
from src.demo import run_demo
from src.model_client import LLMError, complete, load_env
from src.structured import StructuredOutputError, summarize_course
from src.tool_agent import answer_with_tools
from src.trace import Trace
from src.validation import check_course_id, check_student_id

SYSTEM_PROMPT = (
    "You are a helpful assistant for university students. "
    "Answer in simple English and keep answers short."
)


def ask(question):
    """Send one question to the LLM and return the text answer."""
    question = (question or "").strip()
    if not question:
        raise ValueError("Please write a question.")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    return complete(messages)["text"]


def show_data(identifier):
    """Print fake data for a student ID or a course ID (no LLM needed)."""
    if check_student_id(identifier) is None:
        courses = tools.get_student_courses(identifier)
        print(json.dumps(courses, indent=2))
        if isinstance(courses, list):
            for course_id in courses:
                show_data(course_id)
    elif check_course_id(identifier) is None:
        print(identifier, json.dumps(tools.get_course_info(identifier)))
        print(identifier, json.dumps(tools.get_course_deadlines(identifier)))
    else:
        raise ValueError("Use an ID like S001 or AI101.")


def chat(question):
    """Let the LLM choose tools. Print the tool calls and the answer."""
    result = answer_with_tools(question, approve=ask_approval)
    for item in result["tool_results"]:
        print("[tool] {}({}) -> {}".format(item["tool"], json.dumps(item["arguments"]), item["outcome"]["status"]))
    print(result["answer"])


def run_goal(goal, demo=False):
    """Run the agent for a goal, print the result and save the trace in logs/."""
    trace = Trace(goal)
    if demo:
        print("OFFLINE DEMO: a fake model is used, not a real LLM.\n")
        result = run_demo()
        trace = Trace(result["state"].goal)
        trace.events = result["trace"]
    else:
        result = run_agent(goal, approve=ask_approval, trace=trace)
    state = result["state"]
    print("Plan:")
    for number, step in enumerate(state.plan, start=1):
        print("  {}. {}".format(number, step))
    print("\n" + result["answer"] + "\n")
    print("Status: {} (stop reason: {})".format(result["status"], result["stop_reason"]))
    print("Steps: {}, tool calls: {}, replans: {}".format(state.steps_taken, state.tool_calls_made, state.replans))
    if result["verification"]:
        print("Verification: {}".format(result["verification"]))
    for warning in state.warnings:
        print("Warning:", warning)
    name = "logs/trace-{}.json".format(datetime.now().strftime("%Y%m%d-%H%M%S"))
    print("Trace saved:", trace.save(name))


def main():
    load_env()
    args = sys.argv[1:]
    if not args:
        args = ["ask", input("Your question: ")]
    command = args[0]
    try:
        if command == "course" and len(args) == 2:
            print(json.dumps(summarize_course(args[1]), indent=2))
        elif command == "data" and len(args) == 2:
            show_data(args[1])
        elif command == "demo":
            run_goal(None, demo=True)
        elif command == "agent":
            run_goal(" ".join(args[1:]))
        elif command == "chat":
            chat(" ".join(args[1:]))
        elif command == "ask":
            print(ask(" ".join(args[1:])))
        else:
            print(ask(" ".join(args)))
    except ValueError as error:
        print("Input error:", error)
        sys.exit(1)
    except (LLMError, StructuredOutputError) as error:
        print("Error:", error)
        sys.exit(1)


if __name__ == "__main__":
    main()
