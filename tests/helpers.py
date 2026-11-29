"""Helpers for tests: a fake LLM that returns prepared answers."""

import copy


class ScriptedLLM:
    """A fake model. Give it a list of answers; it returns them one by one."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, messages, tools=None):
        self.calls.append({"messages": copy.deepcopy(messages), "tools": tools})
        if not self.responses:
            raise AssertionError("The fake model has no more answers.")
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def text_response(text):
    """A model answer that is only text."""
    return {"text": text, "tool_calls": [], "message": {"role": "assistant", "content": text}}


def tool_response(*calls):
    """A model answer that asks for tools. Each call is (name, arguments_dict)."""
    import json
    tool_calls = []
    raw = []
    for index, (name, arguments) in enumerate(calls, start=1):
        call_id = "call_{}".format(index)
        tool_calls.append({"id": call_id, "name": name, "arguments": arguments})
        raw.append({"id": call_id, "type": "function", "function": {"name": name, "arguments": json.dumps(arguments)}})
    return {"text": "", "tool_calls": tool_calls, "message": {"role": "assistant", "content": None, "tool_calls": raw}}
