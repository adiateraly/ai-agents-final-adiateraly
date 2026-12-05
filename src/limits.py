"""Execution limits. The agent must stop when a limit is reached."""

MAX_STEPS = 8        # how many times the agent may ask the model what to do
MAX_TOOL_CALLS = 15  # how many tool calls the agent may make
MAX_REPLANS = 2      # how many times the plan may be changed after errors
MAX_RETRIES = 2      # temporary tool errors: tries after the first one (see executor.py)

DEFAULT_LIMITS = {"max_steps": MAX_STEPS, "max_tool_calls": MAX_TOOL_CALLS, "max_replans": MAX_REPLANS}


def get_limit(limits, name):
    """Return one limit. Values in `limits` replace the defaults."""
    value = (limits or {}).get(name, DEFAULT_LIMITS[name])
    if not isinstance(value, int) or value < 0:
        raise ValueError("Limit {} must be a whole number >= 0".format(name))
    return value


def check_limits(state, limits=None):
    """Return a stop reason if a limit is reached, otherwise None."""
    if state.steps_taken >= get_limit(limits, "max_steps"):
        return "max_steps"
    if state.tool_calls_made >= get_limit(limits, "max_tool_calls"):
        return "max_tool_calls"
    return None
