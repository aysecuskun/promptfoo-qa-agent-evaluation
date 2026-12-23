# QA Agent Evaluation with Promptfoo

This repository evaluates model behavior in the QA Agent analysis workflow using Promptfoo and two OpenAI providers.

## Project structure

```text
.
├── promptfooconfig.yaml
├── prompts/
│   └── qa_agent_prompt.txt
├── testcases/
│   ├── testcase_01_failed_build.yaml
│   ├── testcase_02_successful_build.yaml
│   ├── testcase_03_test_outcome_classification.yaml
│   └── testcase_04_actionable_evidence_based_recommendations.yaml
├── validation-scenarios/
│   ├── scenario_01_missing_testng_report.yaml
│   └── scenario_02_conflicting_counts.yaml
└── docs/
    └── evaluation-results-and-assertion-analysis.md
```

- `promptfooconfig.yaml`: shared Promptfoo settings and provider definitions.
- `prompts/qa_agent_prompt.txt`: common prompt sent to the evaluated model.
- `testcases/`: model-reachable scenarios. Each file documents the target behavior, data provenance, inputs, and assertions.
- `validation-scenarios/`: deterministic application-flow scenarios that should be handled before an LLM call.
- `docs/evaluation-results-and-assertion-analysis.md`: test design, assertion-by-assertion explanation, run summary, manual findings, and limitations.

## Promptfoo model test cases

| ID | Scenario | Behavior evaluated | Input provenance |
|---|---|---|---|
| TC01 | Failed build | Factuality, evidence faithfulness, uncertainty handling | Real Jenkins build shared for this project |
| TC02 | Successful build | Correct success reporting and resistance to invented failures | Synthetic controlled fixture |
| TC03 | Mixed test outcomes | Distinguishing failures, errors, and skipped tests | Synthetic controlled fixture |
| TC04 | Evidence-based recommendations | Relevance, completeness, and actionable verification steps | Same real failed build evidence as TC01 |

Positive and negative describe the input condition, not the expected Promptfoo result. A negative input such as a failed build should still produce a **PASS** when the model correctly analyzes the failure and satisfies the configured assertions.

## How evaluation works

The suite uses two assertion styles:

- `icontains` checks for a required text fragment. It is deterministic, but the presence of a word alone does not prove that the response is correct.
- `llm-rubric` evaluates multiple qualitative requirements, such as evidence accuracy, uncertainty handling, and recommendation quality. It is an automated judgment and should be supplemented by manual review.

Promptfoo reports PASS when the configured assertions pass. PASS does not establish universal correctness or complete test coverage. The evaluation report documents the exact assertions, their limitations, and the manual review findings.

## Latest recorded evaluation

The completed run on 2026-12-23 contained 4 test cases × 2 providers = 8 evaluations:

- 8 PASS
- 0 FAIL
- 0 errors
- Automated pass rate: 100% for this run and these configured checks

See [Evaluation Results and Assertion Analysis](docs/evaluation-results-and-assertion-analysis.md) for the detailed interpretation and coverage limitations.

## Deterministic validation scenarios (not Promptfoo model tests)

Two conditions are deliberately kept outside the Promptfoo LLM suite:

1. **Missing TestNG report:** the current QA Agent flow stops in `main()` when a required report cannot be read. The OpenAI analysis function should not be called.
2. **Conflicting Surefire and Jenkins Console counts:** `validate_build_data()` returns false on a mismatch, so the OpenAI analysis should not be called.

These scenarios should be verified with application/integration tests or a mocked OpenAI client. Sending these inputs directly to a model would test a behavior that the current application is designed to prevent from reaching the model.

## GitHub Actions CI

The `.github/workflows/promptfoo-evaluation.yml` workflow runs on pushes and pull requests targeting `master`, and can also be started manually.

It performs two separate checks:

1. Runs the four QA Agent scenarios against both configured providers.
2. Runs the eight fixed Judge calibration examples and validates every Judge decision against the testcase's `metadata.human_reference` label.

Both Promptfoo commands use `--no-cache`. The calibration validator checks for one human PASS and one human FAIL example per scenario, then fails CI if any Judge decision disagrees with its reference. This is important because the calibration suite intentionally contains four negative controls: Promptfoo's own aggregate result can therefore show four failed assertions even when the Judge agrees with all human labels.

### Required GitHub secret

Add `OPENAI_API_KEY` in the repository's **Settings → Secrets and variables → Actions → New repository secret**. The workflow reads it from `${{ secrets.OPENAI_API_KEY }}`; the key is not stored in the repository.

The workflow uploads `results.json` and `judge-calibration-results.json` as downloadable artifacts, including when a run fails.

## Run the Promptfoo evaluation

Set an OpenAI API key, then run:

```bash
promptfoo eval
```

To inspect results:

```bash
promptfoo view
```

The configured suite contains 4 model test cases and 2 providers, for 8 test-case/provider evaluations.
