import os
import unittest
from unittest import mock

from src import model_client


class AssistantMessageTests(unittest.TestCase):
    @mock.patch.dict(os.environ, {"LLM_API_KEY": "k", "LLM_MODEL": "m"}, clear=True)
    def test_tool_call_message_is_ready_to_send_back(self):
        raw = {"choices": [{"message": {"role": "assistant", "content": None, "refusal": None, "tool_calls": [
            {"id": "c1", "type": "function", "function": {"name": "get_course_info", "arguments": '{"course_id": "AI101"}'}}]}}]}
        with mock.patch.object(model_client, "_post_json", return_value=raw):
            result = model_client.complete([{"role": "user", "content": "x"}])
        message = result["message"]
        self.assertEqual(message["role"], "assistant")
        self.assertEqual(message["tool_calls"][0]["id"], "c1")
        self.assertNotIn("refusal", message)
        self.assertEqual(message["tool_calls"][0]["function"]["arguments"], '{"course_id": "AI101"}')


if __name__ == "__main__":
    unittest.main()
