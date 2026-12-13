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


if __name__ == "__main__":
    unittest.main()
