# Semester Week 14 Progress Report

## Completed Work

- I wrote the state of the agent (`src/state.py`): goal, plan, steps, tool calls, facts, errors and stop reason.
- I wrote the planner (`src/planner.py`). The LLM makes a plan as JSON. If the plan is not valid, a default plan is used.
- I wrote the first limits (`src/limits.py`) and the agent loop (`src/agent.py`) with many steps.
- The agent changes the plan after a failed tool call (maximum two times).
- The agent stops when the goal is done, when a limit is reached or when the model API fails.
- I added the command `agent`. It saves a trace in the `logs/` folder.
- I selected a research paper and wrote `reports/paper-selection.md`. The project has 61 tests now.

## Important Commits

- Commit hash: 64b44ad
- Description: state, planner, limits and agent loop
- Link: https://github.com/adiateraly/ai-agents-final-adiateraly/commit/64b44ad

- Commit hash: 15896e5
- Description: paper selection, `agent` command and tests
- Link: https://github.com/adiateraly/ai-agents-final-adiateraly/commit/15896e5

## Current Functionality

I can run `python main.py agent "Find all deadlines for student S001 and generate a chronological study plan."`. The agent gets the courses first, then the deadlines of each course, and writes a plan. It prints the plan, the answer, the status, the stop reason and where the trace is saved.

## Problems Encountered

- The next tool call depends on the result of the previous call (courses first, then deadlines).
- An agent can run forever if nothing stops it.
- It was hard to choose a paper that is recent, technical and not too difficult.

## Solutions

- The agent keeps all results in the state and in the message history, so the model can use earlier results in the next step.
- I added limits and stop reasons (goal_completed, max_steps, max_tool_calls, llm_error).
- I searched for papers about LLM agents from the last months and chose a paper about the safety of tool-using agents. It fits my project because my agent also has guardrails.

## What I Learned

- The agent loop: plan, choose action, run tool, observe, update state, continue or stop.
- What replanning is and why it needs a limit.
- Why every run needs a clear stop reason.
- How to read the abstract of a research paper.
- AI help: I used an AI assistant (Claude).

## Next Week

- Add guardrails: untrusted data, injection warnings, repeated-failure stop.
- Check the final answer before saying that the task is completed.
- Write the four required guardrail tests and reach more than 12 tests.
