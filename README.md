# QA Agent Evaluation with Promptfoo

This repository evaluates the analysis output of the QA Agent using Promptfoo and two OpenAI model providers.

## Project structure

```text
.
├── promptfooconfig.yaml
├── prompts/
│   └── qa_agent_prompt.txt
└── testcases/
    ├── testcase_01_failed_build.yaml
    ├── testcase_02_successful_build.yaml
    ├── testcase_03_missing_evidence.yaml
    └── testcase_04_conflicting_evidence.yaml
```

- `promptfooconfig.yaml`: shared Promptfoo configuration and provider definitions.
- `prompts/qa_agent_prompt.txt`: common instructions sent to the evaluated model.
- `testcases/`: independent test cases. Each file contains its own input variables and assertions.

## Test scenarios

| Test case | Scenario | Main behavior evaluated |
|---|---|---|
| 01 | Failed Jenkins build | Correctly analyze failed tests and avoid unsupported root-cause claims |
| 02 | Successful Jenkins build | Report successful execution without inventing failures |
| 03 | Missing evidence | Identify the unavailable TestNG report and avoid guessing its results |
| 04 | Conflicting evidence | Detect and report differences between Surefire, Jenkins Console, and TestNG |

The first scenario is based on a real Jenkins build. Scenarios 02–04 are controlled evaluation fixtures created to test specific model behaviors; they are not represented as real Jenkins build records.

## Quick start

1. Install a Promptfoo-compatible Node.js version and Promptfoo.
2. Set your OpenAI API key in the environment:

```bash
# Windows Command Prompt
set OPENAI_API_KEY=your_api_key

# PowerShell
$env:OPENAI_API_KEY="your_api_key"
```

3. Pull the repository and run the evaluation:

```bash
git pull origin master
promptfoo eval
```

The suite currently contains 4 test cases and 2 providers, producing 8 test-case/provider evaluations.

To view the results:

```bash
promptfoo view
```

## Important evaluation note

A passing Promptfoo result means the model output passed the assertions configured for that test case. It does not prove that the model is universally correct or that every LLM quality dimension has been fully measured. The rubric and deterministic assertions should be reviewed as the test suite evolves.

## Learn more

- [Promptfoo configuration guide](https://www.promptfoo.dev/docs/configuration/guide/)
- [Promptfoo test cases](https://www.promptfoo.dev/docs/configuration/test-cases/)
- [Promptfoo assertions](https://www.promptfoo.dev/docs/configuration/expected-outputs/)
