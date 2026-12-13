import json
import os
import tempfile
import unittest
from unittest import mock

from src.trace import Trace, redact


class TraceTests(unittest.TestCase):
    def test_api_keys_are_hidden(self):
        with mock.patch.dict(os.environ, {"LLM_API_KEY": "my-secret-key-123"}):
            hidden = redact({"a": "key is my-secret-key-123", "b": ["sk-abcdefghijk1234"]})
        self.assertNotIn("my-secret-key-123", json.dumps(hidden))
        self.assertNotIn("sk-abcdefghijk1234", json.dumps(hidden))

    def test_trace_is_saved_as_json(self):
        trace = Trace("goal")
        trace.log_trace("goal", goal="goal")
        with tempfile.TemporaryDirectory() as folder:
            path = trace.save(os.path.join(folder, "logs", "t.json"))
            with open(path) as handle:
                saved = json.load(handle)
        self.assertEqual(saved["events"][0]["type"], "goal")


if __name__ == "__main__":
    unittest.main()
