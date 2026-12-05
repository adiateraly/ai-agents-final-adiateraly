"""Planning: ask the LLM for a short list of steps, and check it."""

from src.model_client import LLMError, complete
from src.structured import StructuredOutputError, extract_json

MAX_PLAN_STEPS = 8
DEFAULT_PLAN = [
    "Find the data that is needed with the tools",
    "Check that the data is complete",
    "Write the final answer",
]
TOOL_NAMES = "get_student_courses, get_course_info, get_course_deadlines, get_course_notes, save_study_plan"


def validate_plan(data):
    """Return the list of steps or raise StructuredOutputError."""
    steps = data.get("steps") if isinstance(data, dict) else None
    if not isinstance(steps, list) or not 1 <= len(steps) <= MAX_PLAN_STEPS:
        raise StructuredOutputError("steps must be a list of 1 to {} items".format(MAX_PLAN_STEPS))
    for step in steps:
        if not isinstance(step, str) or not step.strip() or len(step) > 200:
            raise StructuredOutputError("each step must be a short non-empty text")
    return [step.strip() for step in steps]


def make_plan(goal, llm=complete, errors=None):
    """Ask the model for a plan. If the answer is not valid, use the default plan.

    errors: a list of short texts about problems (used when we make a new plan).
    """
    request = (
        "Goal: {}\nTools you can use: {}\n"
        'Write a short plan (2 to 6 steps). Reply with JSON only: {{"steps": ["step 1", "step 2"]}}'
    ).format(goal, TOOL_NAMES)
    if errors:
        request += "\nThese problems happened already: {}\nMake a NEW plan that avoids them.".format("; ".join(errors))
    messages = [
        {"role": "system", "content": "You are the planner of a student assistant agent. Reply with JSON only."},
        {"role": "user", "content": request},
    ]
    try:
        return validate_plan(extract_json(llm(messages)["text"]))
    except (StructuredOutputError, LLMError):
        return list(DEFAULT_PLAN)
