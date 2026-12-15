"""Check the final answer before we say "completed".

Possible results:
    completed   all important dates found by the tools are in the answer
    partial     some dates are missing, or the order is wrong
    failed      there is no answer
    unverified  there was nothing we could check
"""

import re
from datetime import date as _date

ORDER_WORDS = ("plan", "chronolog", "order", "sort", "schedule")

MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]


def _find_date(iso_date, text, last=False):
    """Return the position of a date in the text, or -1.

    The tools give dates like 2026-12-10, but the model often writes
    "December 10, 2026" or "10 December 2026". All these forms are accepted.
    """
    position = text.rfind(iso_date) if last else text.find(iso_date)
    if position != -1:
        return position
    try:
        day = _date.fromisoformat(iso_date)
    except ValueError:
        return -1
    month = MONTHS[day.month - 1]
    names = "(?:{}|{})".format(month, month[:3])
    year = r"(?:,?\s+{})".format(day.year)
    no_other_year = r"(?!,?\s*\d{4})"
    day_text = r"{}(?:st|nd|rd|th)?(?!\d)".format(day.day)
    patterns = [
        r"\b{n}\.?\s+{d}(?:{y}|{o})".format(n=names, d=day_text, y=year, o=no_other_year),
        r"\b{d}\s+(?:of\s+)?{n}\b(?:{y}|{o})".format(n=names, d=day_text, y=year, o=no_other_year),
    ]
    found = []
    for pattern in patterns:
        matches = list(re.finditer(pattern, text, flags=re.IGNORECASE))
        if matches:
            found.append((matches[-1] if last else matches[0]).start())
    if not found:
        return -1
    return max(found) if last else min(found)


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

    missing = [date for date in expected if _find_date(date, answer) == -1]
    order_ok = None
    if any(word in state.goal.lower() for word in ORDER_WORDS) and not missing:
        # The answer may first list the dates by course and then give the plan.
        # So the order is checked on the last mention of every date (the plan).
        positions = [_find_date(date, answer, last=True) for date in expected]
        order_ok = positions == sorted(positions)
    status = "completed"
    if missing or order_ok is False:
        status = "partial"
    return {"status": status, "checked": len(expected), "missing": missing, "order_ok": order_ok}
