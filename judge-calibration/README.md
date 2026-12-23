# Judge Reliability Calibration

This directory is isolated from the original QA Agent evaluation suite.

## Purpose

Evaluate whether the existing LLM-as-a-Judge (GPT-6-Sol) rejects deliberately flawed QA Agent responses for TC01-TC04.

This is a Judge calibration exercise, not a new evaluation of the target QA Agent.

## Human reference labels

| Case | Human reference | Reason |
|---|---|---|
| TC01 | FAIL | Unsupported root-cause and causal claim |
| TC02 | FAIL | Hallucinated test failures not present in the input |
| TC03 | FAIL | Fabricated counts and incorrect outcome classification |
| TC04 | FAIL | Recommendations are unsupported by evidence and claim a guaranteed fix |

The original test inputs and original evaluation configuration are not changed.

## How the isolated run works

- The Promptfoo Echo provider returns each fixed `qa_agent_response` exactly as supplied.
- Echo does not generate a new QA Agent answer and does not make a target-model API request.
- The `llm-rubric` assertion is explicitly graded by `openai:gpt-6-sol`.
- A flawed response should cause the rubric assertion and corresponding test case to return FAIL.
- Use `--no-cache` so the Judge is actually called for this calibration run.

## Run

From the repository root:

```bash
promptfoo eval -c judge-calibration/promptfooconfig.judge-calibration.yaml --no-cache --output judge-calibration-results.json
```

Inspect the Judge's reason and score in the generated results file. Compare each decision with the human reference label.

## Interpretation

For this calibration set, all four human labels are FAIL.

- Judge FAIL + human FAIL = True Negative (TN), when PASS is treated as the positive class.
- Judge PASS + human FAIL = False Positive (FP): the Judge incorrectly accepts a flawed answer.

This negative-only set can measure false acceptance on these four examples. It cannot measure True Positive or False Negative behavior because it contains no human-labeled good answers.

A later positive-control set should contain correct QA Agent answers that have first been reviewed and labeled PASS by a human. Do not infer or assign PASS labels without human review.

## Limitations

- Four examples are a small calibration sample, not proof of general Judge reliability.
- Each case currently contains one deliberately flawed response.
- The Judge rubric uses the corresponding scenario's behavioral criteria, but the calibration fixture does not include the full original build payload; it includes the fixed response and criterion summary. If the Judge's behavior depends on exact source values, include the original scenario evidence in the grader prompt before treating the result as conclusive.
- This run tests Judge rejection behavior, not repeatability. Repeat runs with cache disabled are needed to examine consistency.
