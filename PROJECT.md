# Academic Planner Agent

An AI agent for university students. It answers questions about courses and deadlines and builds a study plan.
Project for CSS 4007. Level A (autonomous agent).

## What works now (week 17)

- The program sends a question to an LLM (OpenAI API) and prints the answer. Errors are handled (no key, wrong key, wrong model, no internet, bad answer).
- Fake data and four read-only tools (student courses, course info, deadlines, notes). Arguments and results are checked. The LLM can return a checked JSON summary of a course.
- The LLM chooses tools by itself. A permission policy and a user approval protect the tool that writes a file. Every tool call is saved in a trace.
- The agent works in many steps: it makes a plan, uses tools, keeps a state, changes the plan after an error and stops with a clear reason.
- Guardrails: limits, untrusted-data markers, injection warnings, repeated-failure stop, and a check of the final result (completed, partial, failed, unverified).
- The agent stops when the model repeats the same call (loop). Offline demo with a fake model. Evaluation script that writes the test results.

## What you need

- Python 3.10 or newer
- An OpenAI API key (platform.openai.com)
- No extra packages. The program uses only the standard Python library.

## Setup

1. Copy `.env.example` to a new file named `.env`.
2. Open `.env` and write your values:

   ```text
   LLM_API_KEY=your-secret-key
   LLM_MODEL=your-model-name
   ```

3. The `.env` file is ignored by Git, so your key stays on your computer.

## Run

```text
python main.py "Say hello in one short sentence."   # ask the LLM
python main.py course AI101                          # LLM summary as checked JSON
python main.py data S001                             # show the fake data (no key needed)
python main.py chat "When is the AI101 exam?"        # the LLM chooses tools
python main.py agent "Find all deadlines for student S001 and generate a chronological study plan."
python main.py demo                                  # offline demo, fake model, no key
```

The agent saves a trace of every run in the `logs/` folder.

## Run the tests

```text
python -m unittest -v
```

The tests use a fake model and need no key and no internet.

To run all tests and save the results in `reports/evaluation-results.md`:

```text
python run_evaluation.py
```

## How the agent works

```text
Goal -> plan -> choose action (LLM) -> permission check -> argument check -> approval (if needed)
     -> run tool -> observe result (untrusted data) -> update state + trace -> check limits
     -> continue / change plan / stop -> check the result -> final answer
```

State (`src/state.py`) keeps: goal, plan, steps, tool calls, facts found, errors, warnings and the stop reason.

## Tools and permissions

| Tool | Access | Approval |
|---|---|---|
| get_student_courses | read | no |
| get_course_info | read | no |
| get_course_deadlines | read | no |
| get_course_notes | read | no |
| save_study_plan | write (only `output/`) | yes, every time |

Any other tool name is denied. The rules are in `src/permissions.py` and are checked in code, not only in the prompt.

## Guardrails

- **Permissions and approval:** only allowed tools run. Writing a file needs a yes from the user.
- **Argument checks:** wrong types, IDs, file names and long texts are rejected before a tool runs.
- **Prompt injection:** tool results are wrapped as untrusted data, suspicious text is flagged in the trace, and forbidden actions are blocked by the code.
- **Limits:** `MAX_STEPS`, `MAX_TOOL_CALLS`, `MAX_REPLANS`, `MAX_RETRIES`, `MAX_TOOL_FAILURES` in `src/limits.py`.
- **Failure recovery:** temporary tool errors are retried, then the agent stops with a clear reason.
- **Verification:** the final answer is checked against the data found by the tools.
- **Trace:** every action is saved. API keys are hidden.

## Files

| File | What it does |
|---|---|
| `main.py` | Command line |
| `src/model_client.py` | Sends requests to the LLM, handles API errors |
| `src/data.py` | Fake data |
| `src/tools.py` | The tools |
| `src/validation.py` | Checks for tool arguments and results |
| `src/structured.py` | Checked JSON from the LLM |
| `src/tool_schemas.py` | Tool descriptions for the LLM |
| `src/permissions.py` | Permission policy |
| `src/approval.py` | Asks the user for approval |
| `src/executor.py` | Runs one tool call safely |
| `src/tool_agent.py` | Simple tool-using assistant (level C) |
| `src/trace.py` | Trace of actions (secrets hidden) |
| `src/state.py` | State of the agent |
| `src/planner.py` | Plan and new plan |
| `src/limits.py` | Execution limits |
| `src/agent.py` | The autonomous agent loop |
| `src/guardrails.py` | Untrusted-data markers and injection warnings |
| `src/verify.py` | Checks the final answer |
| `src/demo.py` | Offline demo with a fake model |
| `run_evaluation.py` | Runs the tests and saves the results |
| `tests/` | Automatic tests |
| `reports/` | Proposal, weekly reports, final report |

## Known limitations

- The data is fake and small (3 courses, 3 students).
- The tests use a fake model. Real model answers can be different, so the agent must always check and limit them.
- The injection detector uses a list of phrases. New phrases can pass it. The strong protection is the permission policy, not the detector.
- The verification checks dates only (deadlines and exam dates).
- One agent, no memory between runs.

## AI assistance

An AI assistant (Claude) helped to write the code, the tests and the documents. I ran and tested the code, and I am responsible for understanding and explaining it.
