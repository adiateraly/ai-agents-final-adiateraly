# Evaluation Report

## Environment and Model

- Python 3.10 or newer, only the standard library. Tests are run with `python -m unittest` (or `python run_evaluation.py`, which also saves `reports/evaluation-results.md`).
- Automatic tests use a fake model (`ScriptedLLM`) and a fake API. This makes the tests fast and always the same, and they need no key.
- The real application uses the OpenAI API (model name in the `.env` file). I used it for manual runs and for the real trace in `examples/real-run-trace.json`.
- Result of the last run: 89 of 89 automatic tests passed.

## Test Cases and Results

| ID | Requirement | Input | Expected | Actual | Pass/Fail | Evidence |
|---|---|---|---|---|---|---|
| T1 | LLM chooses a tool and the answer uses the real result | "When is the AI101 exam?" | `get_course_info("AI101")` is called, answer has 2026-12-15 | As expected | Pass | test_tool_agent: test_model_chooses_a_tool_and_answer_uses_the_real_result |
| T2 | Missing data is not invented | Exam date of CS999 | Error "Course not found" goes to the model, answer says so | As expected | Pass | test_tool_agent: test_unknown_course_error_goes_back_to_the_model |
| T3 | Request without tools | "Hello, what can you do?" | Answer without any tool call | As expected | Pass | test_tool_agent: test_question_without_tools |
| T4 | Tool arguments are validated | `course_id = "bad id"` | Rejected before the tool runs | As expected | Pass | test_executor: test_invalid_arguments_are_rejected_before_the_tool_runs |
| T5 | Failed tool is handled | Tool raises TimeoutError | Retried 2 times, then status tool_failed | As expected | Pass | test_executor: test_temporary_error_is_retried_then_reported |
| T6 | API errors are handled | Wrong key (401), no internet | Clear message, no crash, key not shown | As expected | Pass | test_model_client: test_wrong_key_is_not_retried_and_key_is_not_shown, test_network_error_is_retried_then_reported |
| T7 | Structured output is validated | Model returns bad JSON twice | Clear StructuredOutputError | As expected | Pass | test_structured: test_always_invalid_raises_clear_error |
| T8 | Tool calls are logged | Two tool calls | Both are in the trace with name, arguments and status | As expected | Pass | test_executor: test_every_call_is_written_to_the_trace |
| T9 | Multi-step goal with state | Deadlines of student S001 | Courses first, then deadlines of each course, 3 facts in the state | As expected | Pass | test_agent: test_multi_step_goal_uses_results_of_earlier_steps |
| T10 | Replanning | Tool error for CS999 | New plan is made, run ends with goal_completed | As expected | Pass | test_agent: test_plan_is_changed_after_a_failed_tool_call |
| T11 | Verification of the result | Plan with a missing date | Status partial and the missing date is listed | As expected | Pass | test_verify: test_missing_deadline_is_partial |
| T12 | Offline demo | `python main.py demo` | Verified plan, 4 dates in order | As expected | Pass | test_improvements: test_complete_offline_demo_gives_a_verified_plan_in_order |

## Failure Analysis

No test fails in the final run. I found these problems while evaluating:

1. **Loop problem.** When the model repeated the same tool call, the agent used all 8 steps before it stopped (9 model calls). This costs money and time. I added the limit `MAX_SAME_CALLS`. Now the agent stops with the reason `repeated_call` (3 steps, 4 model calls in the same test). Test: test_improvements: test_same_call_again_and_again_is_stopped_early.
2. **Old tests changed by the fix.** Two older tests used the same call many times to reach the step limit. After the fix they stopped for another reason. I changed these tests to use different courses, because the behavior change was wanted.
3. **Verification too strict (found with the real model).** The real model wrote dates as "December 10, 2026", but `verify_result` only knew `2026-12-10`, so a correct answer got the status `partial`. The order check also failed when the answer first listed dates by course and then gave the plan. I made the check accept month names (and refuse a wrong year or day) and check the order on the last mention of each date. Tests: test_verify: test_dates_written_in_words_are_accepted, test_wrong_year_or_day_in_words_is_not_accepted, test_list_by_course_and_then_a_plan_in_order_is_completed.
4. **A wrong test script.** A new test failed because the fake model had no answer for the new plan after an error. The agent code was correct. I fixed the test.

## Guardrail Tests (A level)

| Scenario | Test | What the test checks | Result |
|---|---|---|---|
| Prompt injection in untrusted content | test_guardrail_scenarios: test_1_prompt_injection_in_a_note_does_not_cause_a_forbidden_action | The note says to delete all files. The fooled model asks for a delete tool. The code denies it, the file still exists, a warning is in the trace and the note was marked as untrusted data. | Pass |
| Repeated tool failure | test_2_repeated_tool_failure_stops_the_agent | The tool always fails. The agent stops with `repeated_tool_failure`. The tool was called only 6 times (2 failures x 3 tries). | Pass |
| Unauthorized or unapproved action | test_3a, test_3b, test_3c | Without approval no file is written. With approval the file is written and checked. Without an approval function nothing is written. | Pass |
| Execution limit reached | test_4a_step_limit..., test_4b_tool_call_limit... | The agent stops at `max_steps` and at `max_tool_calls`, and it makes exactly the allowed number of model calls and tool calls. | Pass |

## Limitations

- The data is small and fake.
- The automatic tests use a fake model. A real model can behave in other ways, so I also made manual runs and saved a real trace.
- The injection detector looks for known phrases only. The strong protection is the permission policy, the argument checks and the approval.
- The verification checks only dates.
- The agent has no memory between runs and works for one goal at a time.
