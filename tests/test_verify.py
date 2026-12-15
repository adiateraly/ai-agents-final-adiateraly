import unittest

from src.state import AgentState
from src.verify import verify_result

DEADLINES_AI = [{"date": "2026-12-10", "title": "A"}, {"date": "2026-12-15", "title": "B"}]
DEADLINES_ML = [{"date": "2026-12-12", "title": "C"}, {"date": "2026-12-18", "title": "D"}]


def make_state(goal, answer):
    state = AgentState(goal=goal)
    state.add_fact("get_course_deadlines", {"course_id": "AI101"}, DEADLINES_AI)
    state.add_fact("get_course_deadlines", {"course_id": "ML201"}, DEADLINES_ML)
    state.final_answer = answer
    return state


class VerifyTests(unittest.TestCase):
    def test_complete_plan_in_the_right_order(self):
        state = make_state("Make a study plan", "2026-12-10 then 2026-12-12 then 2026-12-15 then 2026-12-18")
        self.assertEqual(verify_result(state)["status"], "completed")

    def test_missing_deadline_is_partial(self):
        state = make_state("Make a study plan", "2026-12-10 then 2026-12-12 then 2026-12-18")
        result = verify_result(state)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["missing"], ["2026-12-15"])

    def test_wrong_order_is_partial(self):
        state = make_state("Make a study plan", "2026-12-18 then 2026-12-15 then 2026-12-12 then 2026-12-10")
        self.assertEqual(verify_result(state)["status"], "partial")

    def test_nothing_to_check_is_unverified(self):
        state = AgentState(goal="Hello")
        state.final_answer = "Hi!"
        self.assertEqual(verify_result(state)["status"], "unverified")

    def test_empty_answer_is_failed(self):
        self.assertEqual(verify_result(make_state("x", "  "))["status"], "failed")

    def test_dates_written_in_words_are_accepted(self):
        answer = "December 10, 2026: A. 12 December 2026: C. Dec 15, 2026: B. December 18th, 2026: D."
        result = verify_result(make_state("Make a study plan", answer))
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["missing"], [])
        self.assertTrue(result["order_ok"])

    def test_wrong_year_or_day_in_words_is_not_accepted(self):
        answer = "December 10, 2025 and December 1, 2026 and December 15, 2026 and December 18, 2026"
        result = verify_result(make_state("Make a study plan", answer))
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["missing"], ["2026-12-10", "2026-12-12"])

    def test_wrong_order_in_words_is_partial(self):
        answer = "December 18, 2026, December 15, 2026, December 12, 2026, December 10, 2026"
        self.assertEqual(verify_result(make_state("Make a study plan", answer))["status"], "partial")

    def test_list_by_course_and_then_a_plan_in_order_is_completed(self):
        answer = ("AI101: December 10, 2026 and December 15, 2026. ML201: December 12, 2026 and December 18, 2026. "
                  "Plan: December 10, 2026, December 12, 2026, December 15, 2026, December 18, 2026.")
        result = verify_result(make_state("Make a chronological study plan", answer))
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["order_ok"])

if __name__ == "__main__":
    unittest.main()
