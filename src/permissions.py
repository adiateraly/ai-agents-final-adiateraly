"""Permission policy: which tools may run, and which need the user's approval.

This is checked in our code, so the LLM cannot skip it, even if it is asked
to do something bad by a text it has read.
"""

POLICY = {
    "get_student_courses": {"access": "read", "needs_approval": False},
    "get_course_info": {"access": "read", "needs_approval": False},
    "get_course_deadlines": {"access": "read", "needs_approval": False},
    "get_course_notes": {"access": "read", "needs_approval": False},
    "save_study_plan": {"access": "write", "needs_approval": True},
}


def check_permission(tool_name):
    """Return "allowed", "needs_approval" or "denied"."""
    rule = POLICY.get(tool_name)
    if rule is None:
        return "denied"
    if rule["needs_approval"]:
        return "needs_approval"
    return "allowed"
