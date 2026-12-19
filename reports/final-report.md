# Final Report

## Fork URL and Final Commit Hash

- Fork URL: https://github.com/adiateraly/ai-agents-final-adiateraly
- Final commit hash: ee4d403 (https://github.com/adiateraly/ai-agents-final-adiateraly/commit/ee4d403)

## Demonstrated Level and Functionality

Level A: an autonomous agent that completes multi-step goals.

The Academic Planner Agent answers questions about courses and deadlines and builds a study plan. It has five tools, a plan, an execution state, limits, guardrails, verification of the result and a full trace. The project has 89 automatic tests, including the four required guardrail scenarios.

## Setup and Execution

See `PROJECT.md`. Short version:

1. Install Python 3.10 or newer.
2. Copy `.env.example` to `.env` and write `LLM_API_KEY` and `LLM_MODEL`.
3. Run `python main.py agent "Find all deadlines for student S001 and generate a chronological study plan."`
4. Run the tests with `python -m unittest -v` or `python run_evaluation.py`.
5. Run `python main.py demo` for an offline demo with a fake model.

## Architecture and Decisions

```text
Goal -> plan (LLM) -> choose action (LLM) -> permission check -> argument check -> approval
     -> run tool -> observe result (untrusted data) -> update state + trace -> check limits
     -> continue / change plan / stop -> verify result -> final answer
```

Main decisions:

- **Own code for safety.** Permissions, argument checks, approval and limits are in Python code. The LLM cannot skip them.
- **Standard library only.** The model client uses `urllib`, so there is nothing to install.
- **Fake model for tests.** Tests are fast, repeatable and free.
- **Tool results are data.** They are marked as untrusted and cannot give orders.
- **Clear stop reasons.** Every run ends with one: goal_completed, max_steps, max_tool_calls, repeated_tool_failure, repeated_call or llm_error.

## Evaluation Results and Limitations

89 of 89 automatic tests pass (`reports/evaluation-results.md`, `reports/evaluation-report.md`). In week 16 I found a loop problem (the agent repeated the same call until the step limit) and fixed it with the `repeated_call` stop. The main limits: small fake data, tests with a fake model, a phrase-based injection detector and a verification that checks dates only.

## Tool Selection Evidence (C/A)

- The LLM chooses the tool. There is no hard-coded routing in the code: the program sends the tool descriptions (`src/tool_schemas.py`) and runs what the model asks for.
- Test T1 (`test_tool_agent`) shows the model choosing `get_course_info` for an exam question, and the real result going back into the answer.
- A real run with the real model is saved in `examples/real-run-trace.json`.
- The tools: get_student_courses, get_course_info, get_course_deadlines, get_course_notes, save_study_plan.

## State, Multi-step Trace, and Guardrails (A)

- **State:** `src/state.py` keeps the goal, plan, steps, tool calls, facts, errors, warnings and stop reason.
- **Multi-step trace:** `examples/offline-demo-trace.json` (fake model) and `examples/real-run-trace.json` (real model) show the goal, plan, tool calls with arguments, results, state changes and the stop reason.
- **Guardrails:** permission policy, argument validation, user approval for writing, limits (steps, tool calls, replans, retries, failures, repeated calls), untrusted-data markers with injection warnings, failure recovery and result verification.
- **Guardrail tests:** prompt injection, repeated tool failure, unapproved action and execution limit (`tests/test_guardrail_scenarios.py`).

## Research Paper and Presentation (A)

SentryBench: A Cost-Sensitive Benchmark for Adversarial Robustness of Tool-Using LLM Agents in Public-Safety Deployments. Yusuf, Aditi, Mazed. arXiv 2610.34535, 27 October 2026. https://arxiv.org/abs/2610.34535

The paper shows that an agent that refuses more is not always safer. In their tests, a trust-gating wrapper gave the best result overall: it stopped the attacks without adding over-refusal, and it had the lowest harm on two of the three models. My notes are in `docs/paper-presentation.md`.

## AI Assistance Disclosure

I used an AI assistant (Claude) during the whole project: to understand the task, to write the first version of the code, the tests and the documents. I ran the code and the tests, I studied every file, and I am responsible for the project. I can explain the code. The weekly reports show the work of each week.
