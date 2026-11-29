"""Runs one tool call safely.

Order of the checks (every step is enforced in code):
    1. permission  -> is the tool allowed at all?
    2. arguments   -> are the arguments valid?
    3. approval    -> did the human say yes (for tools that change something)?
    4. run         -> run the tool, try again after temporary errors
    5. output      -> is the result valid?
"""

from src.approval import ask_approval  # noqa: F401  (used by callers)
from src.permissions import check_permission
from src.tools import TOOL_FUNCTIONS
from src.validation import validate_tool_args, validate_tool_output

MAX_TOOL_RETRIES = 2
TEMPORARY_ERRORS = (TimeoutError, ConnectionError)


def _result(status, ok=False, result=None, error=None):
    return {"ok": ok, "status": status, "result": result, "error": error}


def describe_action(name, args):
    """A short text for the approval question."""
    if name == "save_study_plan":
        return "save the study plan to output/{}".format(args.get("file_name"))
    return "run tool {}".format(name)


def execute_tool(name, args, approve=None, trace=None, functions=None):
    """Run a tool call and return {"ok", "status", "result", "error"}.

    status is one of: ok, tool_error, invalid_args, denied, approval_declined,
    tool_failed, invalid_output.
    """
    functions = TOOL_FUNCTIONS if functions is None else functions

    def finish(outcome):
        if trace is not None:
            trace.log_trace("tool_call", tool=name, arguments=args, status=outcome["status"],
                            ok=outcome["ok"], error=outcome["error"])
        return outcome

    permission = check_permission(name)
    if permission == "denied" or name not in functions:
        return finish(_result("denied", error="Tool not allowed: {}".format(name)))

    check = validate_tool_args(name, args)
    if not check["ok"]:
        return finish(_result("invalid_args", error=check["error"]))

    if permission == "needs_approval":
        if approve is None or not approve(describe_action(name, args)):
            return finish(_result("approval_declined", error="The user did not approve this action"))

    result = None
    last_error = "Unknown error"
    for _ in range(MAX_TOOL_RETRIES + 1):
        try:
            result = functions[name](**args)
            break
        except TEMPORARY_ERRORS as error:
            last_error = "{}: {}".format(type(error).__name__, error)
        except Exception as error:  # a bug in the tool: do not retry
            return finish(_result("tool_failed", error="{}: {}".format(type(error).__name__, error)))
    else:
        return finish(_result("tool_failed", error=last_error))

    check = validate_tool_output(name, result)
    if not check["ok"]:
        return finish(_result("invalid_output", error=check["error"]))
    if isinstance(result, dict) and "error" in result:
        return finish(_result("tool_error", result=result, error=result["error"]))
    return finish(_result("ok", ok=True, result=result))
