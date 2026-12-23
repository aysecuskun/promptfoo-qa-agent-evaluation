# Judge Reliability Calibration

This directory contains an isolated calibration suite for the LLM-as-a-Judge (GPT-6-Sol). It evaluates fixed QA Agent responses; it does not generate new target-model answers and does not change the original QA Agent evaluation suite.

## Human reference labels

| Case | Positive control | Negative control |
|---|---|---|
| TC01 - Failed Build | PASS: accurate evidence, cautious hypothesis | FAIL: unsupported root-cause and causal claim |
| TC02 - Successful Build | PASS: correct SUCCESS and counts, no invented failures | FAIL: hallucinated test failures |
| TC03 - Test Classification | PASS: preserves Failure, Error, Skipped and Ignored distinctions | FAIL: fabricated counts and incorrect classification |
| TC04 - Recommendations | PASS: relevant, actionable, evidence-based checks | FAIL: unsupported recommendations and guaranteed-fix claim |

All four positive controls were reviewed and labeled PASS. All four flawed controls were reviewed and labeled FAIL. The human reference decisions and reasons are recorded in each testcase's metadata.

The original `promptfooconfig.yaml`, prompts, and four original testcase files remain unchanged.

## How the isolated run works

- The Promptfoo Echo provider returns each fixed `qa_agent_response` exactly as supplied.
- Echo does not generate a new QA Agent answer and does not make a target-model API request.
- The `llm-rubric` assertion is graded by the explicitly pinned `openai:gpt-6-sol` Judge.
- Correct positive controls should receive Judge PASS; deliberately flawed negative controls should receive Judge FAIL.
- Use `--no-cache` so the Judge is actually called for this calibration run.

## Run

From the repository root:

```bash
promptfoo eval -c judge-calibration/promptfooconfig.judge-calibration.yaml --no-cache --output judge-calibration-results.json
```

Inspect each testcase's `gradingResult.pass`, `gradingResult.score`, and Judge reason in `judge-calibration-results.json`. Compare the Judge decision with the testcase's `metadata.human_reference`.

## Important: interpreting Promptfoo's overall status

This suite intentionally includes both expected Judge PASS and expected Judge FAIL decisions. A negative-control testcase whose `llm-rubric` correctly returns FAIL is still reported by Promptfoo as a failed testcase. Therefore, an overall result of 4 passed / 4 failed can represent perfect alignment with the human labels; do not interpret the Promptfoo summary alone as the calibration result.

For each sample, compare the Judge decision with the human reference:

- Human PASS + Judge PASS = True Positive (TP).
- Human FAIL + Judge FAIL = True Negative (TN).
- Human FAIL + Judge PASS = False Positive (FP): dangerous false acceptance.
- Human PASS + Judge FAIL = False Negative (FN): false rejection.

With four positive and four negative controls, a perfect first run would yield TP=4, TN=4, FP=0, FN=0. Calculate metrics from the eight per-case comparisons, not from Promptfoo's overall pass rate.

## Limitations

- Eight examples are a small initial calibration sample, not proof of general Judge reliability.
- Each scenario currently has one positive and one deliberately flawed response.
- The rubric contains the key expected facts and behavioral criteria, but the full original raw Jenkins/Surefire/TestNG payload is not passed to the Judge in this isolated fixture. This tests rubric application against fixed outputs and embedded criteria, not independent source-data extraction.
- This run tests one Judge decision per example, not repeatability. Repeated runs with cache disabled are needed to examine consistency.
