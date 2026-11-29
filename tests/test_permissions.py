import unittest

from src.permissions import POLICY, check_permission
from src.tool_schemas import TOOL_DEFINITIONS


class PermissionTests(unittest.TestCase):
    def test_read_tools_are_allowed(self):
        self.assertEqual(check_permission("get_course_info"), "allowed")

    def test_write_tool_needs_approval(self):
        self.assertEqual(check_permission("save_study_plan"), "needs_approval")

    def test_unknown_tool_is_denied(self):
        for name in ("delete_files", "run_shell", ""):
            self.assertEqual(check_permission(name), "denied")

    def test_every_tool_shown_to_the_llm_has_a_policy(self):
        names = [tool["function"]["name"] for tool in TOOL_DEFINITIONS]
        self.assertEqual(sorted(names), sorted(POLICY))


if __name__ == "__main__":
    unittest.main()
