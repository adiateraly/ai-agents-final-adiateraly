"""The state of the agent during one task.

The state is the memory of the task: the goal, the plan, what was done,
what was found and what went wrong.
"""

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class AgentState:
    goal: str
    plan: List[str] = field(default_factory=list)
    steps_taken: int = 0
    tool_calls_made: int = 0
    replans: int = 0
    facts: List[dict] = field(default_factory=list)   # results of tools that worked
    errors: List[dict] = field(default_factory=list)  # tool calls that failed
    warnings: List[str] = field(default_factory=list)  # for example: suspicious text
    failure_counts: Dict[str, int] = field(default_factory=dict)  # tool -> number of failures
    call_counts: Dict[str, int] = field(default_factory=dict)     # same call -> how many times
    status: str = "running"  # running, completed, partial, failed, unverified
    stop_reason: Optional[str] = None
    final_answer: Optional[str] = None

    def add_fact(self, tool: str, arguments: dict, result: Any) -> None:
        self.facts.append({"tool": tool, "arguments": arguments, "result": result})

    def add_error(self, tool: str, arguments: dict, status: str, error: Optional[str]) -> None:
        self.errors.append({"tool": tool, "arguments": arguments, "status": status, "error": error})
        if status == "tool_failed":
            self.failure_counts[tool] = self.failure_counts.get(tool, 0) + 1

    def count_call(self, tool: str, arguments: dict) -> int:
        """Count a tool call and return how many times this exact call was made."""
        key = tool + json.dumps(arguments, sort_keys=True)
        self.call_counts[key] = self.call_counts.get(key, 0) + 1
        return self.call_counts[key]

    def summary(self) -> dict:
        """A small copy of the state for the trace and the output."""
        return {
            "goal": self.goal,
            "plan": list(self.plan),
            "steps_taken": self.steps_taken,
            "tool_calls_made": self.tool_calls_made,
            "replans": self.replans,
            "facts_found": len(self.facts),
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "status": self.status,
            "stop_reason": self.stop_reason,
        }
