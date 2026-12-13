"""Check the final answer before we say "completed".

Possible results:
    completed   all important dates found by the tools are in the answer
    partial     some dates are missing, or the order is wrong
    failed      there is no answer
    unverified  there was nothing we could check
"""

ORDER_WORDS = ("plan", "chronolog", "order", "sort", "schedule")


def _expected_dates(state):
    """All dates that the tools returned (exam dates and deadlines)."""
    dates = set()
    for fact in state.facts:
        result = fact["result"]
        if fact["tool"] == "get_course_info" and isinstance(result, dict):
            dates.add(result["exam_date"])
        elif fact["tool"] == "get_course_deadlines" and isinstance(result, list):
            dates.update(item["date"] for item in result)
    return sorted(dates)


def verify_result(state):
    """Return {"status", "checked", "missing", "order_ok"} for the final answer."""
    answer = state.final_answer or ""
    if not answer.strip():
        return {"status": "failed", "checked": 0, "missing": [], "order_ok": None}
    expected = _expected_dates(state)
    if not expected:
        return {"status": "unverified", "checked": 0, "missing": [], "order_ok": None}

    missing = [date for date in expected if date not in answer]
    order_ok = None
    if any(word in state.goal.lower() for word in ORDER_WORDS) and not missing:
        positions = [answer.find(date) for date in expected]
        order_ok = positions == sorted(positions)
    status = "completed"
    if missing or order_ok is False:
        status = "partial"
    return {"status": status, "checked": len(expected), "missing": missing, "order_ok": order_ok}
