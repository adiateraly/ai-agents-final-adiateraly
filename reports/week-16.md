# Semester Week 16 Progress Report

## Completed Work

- I ran all tests and saved the results with `python run_evaluation.py` in `reports/evaluation-results.md`.
- I analysed a weak point: when the model repeats the same tool call, the agent used all 8 steps (9 model calls) before it stopped.
- I fixed it: the agent now stops with the reason `repeated_call` after the same call is made more than two times. Now it needs only 3 steps (4 model calls) in the same test.
- I ran the agent with the real model and found a second weak point: the verification only knew dates like `2026-12-10`, but the model wrote "December 10, 2026". The answer was correct, but the status was `partial`. I fixed `src/verify.py` so it reads both forms, and it now checks the order on the last mention of each date.
- I wrote 9 new tests for loop detection, date formats, edge cases and the offline demo. The project has 89 tests now and they all pass.
- I added the offline demo (`python main.py demo`) with a fake model and saved its trace in `examples/offline-demo-trace.json`.
- I wrote the evaluation report (`reports/evaluation-report.md`) and prepared the paper presentation (`docs/paper-presentation.md`).
- I ran the agent with the real model for my example requests and saved one full trace in `examples/real-run-trace.json`.
- I updated the documentation.

## Important Commits

- Commit hash: 9f6f5f0
- Description: loop detection, new tests and offline demo
- Link: https://github.com/adiateraly/ai-agents-final-adiateraly/commit/9f6f5f0

- Commit hash: 3e1f86b
- Description: evaluation script, evaluation report and paper presentation notes
- Link: https://github.com/adiateraly/ai-agents-final-adiateraly/commit/3e1f86b

## Current Functionality

All 89 tests pass. The agent has limits for steps, tool calls, replans, tool failures and repeated calls. `python main.py demo` shows a full multi-step run without an API key. The evaluation report lists the tests, the guardrail results and the limitations.

## Problems Encountered

- The first version of the loop-stop test used the same tool call many times, so it stopped for a different reason after my fix.
- One of my new tests failed because the fake model had no answer for the new plan after an error.
- The real model gave a correct answer, but `verify_result` said `partial` because of the date format and the order of the lists.
- I needed to explain the research paper in simple words.

## Solutions

- I changed the old tests to use different arguments, because the same call many times is now a loop on purpose.
- I added the missing fake answer for the new plan and the test passed. The code was correct, the test script was not.
- I made `verify_result` accept month names ("December 10, 2026", "10 Dec 2026") and refuse a wrong year or day. I added tests for this and ran the real model again to see the status `completed`.

## What I Learned

- How to evaluate an agent: test results, failure analysis and limitations.
- How to find a weakness by running a bad case, and how to prove the fix with numbers.
- The main idea of the paper: refusing more is not always safer, and a trust gate can be better.
- AI help: I used an AI assistant (Claude) to write the first version of the code.

## Next Week

- Write the final README and the final report.
- Do a last check of all tests and documents.
- Prepare the demonstration, the guardrail challenge and the paper presentation.
