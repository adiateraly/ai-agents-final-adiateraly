# Semester Week 13 Progress Report

## Completed Work

- I updated the model client so it can send tool descriptions and return tool calls and the assistant message.
- I wrote the tool descriptions for the LLM (`src/tool_schemas.py`): five tools.
- I added the tool `save_study_plan`. It writes only in the `output/` folder and checks the file after saving.
- I wrote the permission policy (`src/permissions.py`) and the approval question (`src/approval.py`).
- I wrote the executor (`src/executor.py`). It checks permission, arguments and approval, runs the tool, retries temporary errors and checks the result.
- I wrote a trace that hides API keys (`src/trace.py`) and a tool-using assistant (`src/tool_agent.py`).
- I added the command `chat`. The project has 49 tests now.

## Important Commits

- Commit hash: 297902a
- Description: tool descriptions, permission policy, approval, executor, trace and tool-using assistant, with tests.
- Link: https://github.com/adiateraly/ai-agents-final-adiateraly/commit/297902a

- Commit hash: 0ca7c6d
- Description: week 13 report and updated PROJECT.md.
- Link: https://github.com/adiateraly/ai-agents-final-adiateraly/commit/0ca7c6d

## Current Functionality

I can run `python main.py chat "When is the AI101 exam?"`. The LLM chooses `get_course_info`, the program runs it, the result goes back to the LLM and the answer has the real date. A simple question like "hello" gets an answer without tools. Wrong arguments and unknown tools are rejected before they run. Saving a file asks me for approval.

## Problems Encountered

- The model must get the result of a tool in the right message format, so it can use the result in its answer.
- A tool that writes files is dangerous. A wrong file name can write a file outside the folder.
- When I asked the model to save a study plan, it made a plan with empty placeholders like "[Insert exam date here]". It did not look up the real dates.
- I needed to decide what happens when a tool fails or when the user says no.

## Solutions

- I send the tool call back to the API and then one "tool" message with the result. The model can then use the real data in its answer.
- I allow only simple file names (letters, numbers, "-" and "_", ending with .md or .txt). The tool also checks that the file is inside the output folder.
- I saw that one tool call is not enough for a real study plan. Next week I will build an agent that works in many steps: first find the courses, then the deadlines, then write the plan.
- Each tool call returns a clear status: ok, tool_error, invalid_args, denied, approval_declined, tool_failed or invalid_output. When I answered "no" to the approval question, the file was not saved, and the model told me that it needs my approval.

## What I Learned

- How tool calling works: schema, choice by the LLM, execution, result back to the LLM.
- Why permissions must be in code, not only in the prompt.
- Why a human approval is needed for actions that change something.
- What a trace is and why secrets must not be in it.

## Next Week

- Add the state of the agent and a plan.
- Write the agent loop with many steps and clear stop conditions.
- Change the plan after an error.
- Choose the research paper and write `reports/paper-selection.md`.
