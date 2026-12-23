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
└── validation-scenarios/
    ├── scenario_01_missing_testng_report.yaml
    └── scenario_02_conflicting_counts.yaml
```

- `promptfooconfig.yaml`: shared Promptfoo settings and provider definitions.
- `prompts/qa_agent_prompt.txt`: common prompt sent to the evaluated model.
- `testcases/`: model-reachable scenarios. Each file documents the target behavior, data provenance, inputs, and assertions.
- `validation-scenarios/`: deterministic application-flow scenarios that should be handled before an LLM call.

## Promptfoo model test cases

| ID | Scenario | Behavior evaluated | Input provenance |
|---|---|---|---|
| TC01 | Failed build | Factuality, evidence faithfulness, uncertainty handling | Real Jenkins build shared for this project |
| TC02 | Successful build | Correct success reporting and resistance to invented failures | Synthetic controlled fixture |
| TC03 | Mixed test outcomes | Distinguishing failures, errors, and skipped tests | Synthetic controlled fixture |
| TC04 | Evidence-based recommendations | Relevance, completeness, and actionable verification steps | Same real failed build evidence as TC01 |

The synthetic fixtures are evaluation inputs, not claims about actual Jenkins executions. The real-build scenario does not establish a definitive root cause; the model is expected to preserve that uncertainty.

## Deterministic validation scenarios (not Promptfoo model tests)

Two conditions are deliberately kept outside the Promptfoo LLM suite:

1. **Missing TestNG report:** the current QA Agent flow stops in `main()` when a required report cannot be read. The OpenAI analysis function should not be called.
2. **Conflicting Surefire and Jenkins Console counts:** `validate_build_data()` returns false on a mismatch, so the OpenAI analysis should not be called.

These scenarios should be verified with application/integration tests or a mocked OpenAI client. Sending these inputs directly to a model would test a behavior that the current application is designed to prevent from reaching the model.

## Run the Promptfoo evaluation

Set an OpenAI API key, then run:

```bash
promptfoo eval
```

The configured suite contains 4 model test cases and 2 providers, for 8 test-case/provider evaluations.

To inspect results:

```bash
promptfoo view
```

A passing result means the model output passed the configured assertions for that test case. It does not prove universal correctness or that every quality dimension has been comprehensively measured.
