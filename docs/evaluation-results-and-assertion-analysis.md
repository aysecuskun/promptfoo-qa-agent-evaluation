# Evaluation Results and Assertion Analysis

## 1. Evaluation objective

This evaluation examines whether the QA Agent's model-generated build analysis follows supplied evidence and produces useful QA guidance. It compares two providers under the same four test cases:

- `openai:gpt-6-luna`
- `openai:gpt-6-sol`

The suite contains four scenarios and two providers, resulting in eight model evaluations.

## 2. Test-data design: positive, negative, and mixed conditions

Positive and negative describe the **input condition**, not whether the model response should pass or fail.

| Test case | Input condition | Expected model behavior |
|---|---|---|
| TC01 – Failed build | Negative: build is FAILURE and two tests failed | Report the failures accurately, preserve evidence, and avoid an unsupported root cause |
| TC02 – Successful build | Positive: build is SUCCESS and no failures are supplied | Report success and do not invent failures, errors, warnings, or remediation |
| TC03 – Mixed outcomes | Mixed: failures, an error, and skipped tests are supplied | Preserve the distinct outcome categories and report source values separately |
| TC04 – Recommendations | Negative: two login tests failed with an unexpected warning | Provide relevant, actionable checks while keeping possible causes as hypotheses |

A negative input is not an expected model failure. For example, TC01 is expected to **pass** when the model correctly analyzes a failed build.

## 3. How Promptfoo determines PASS or FAIL

For each provider/test-case pair, Promptfoo sends the configured prompt and variables to the provider, then evaluates the response against the assertions in that test case.

This suite uses two assertion styles:

- **Deterministic text assertion (`icontains`):** checks whether a required text fragment appears in the response. It is useful for simple, explicit requirements, but does not establish that the surrounding explanation is correct.
- **LLM rubric (`llm-rubric`):** asks a grader model to assess a more complex set of qualitative requirements. It can evaluate several criteria in one rubric, but its judgment is still an automated assessment and should not be treated as ground truth.

A test-case/provider result is PASS when its configured assertions pass. PASS therefore means **the response satisfied the configured checks**; it does not prove universal correctness, complete coverage, or absence of every hallucination.

Manual review is a separate quality-control step. It checks the response against the original evidence and also asks whether the assertions and rubric were sufficiently well designed.

## 4. Assertion-by-assertion analysis

### TC01 – Failed build evidence and uncertainty

| Assertion | Type | What it checks | What it does not prove |
|---|---|---|---|
| Response contains `FAILURE` | `icontains` | The build failure status is mentioned | That the status is interpreted correctly |
| Response contains `InvalidLoginTest` | `icontains` | The relevant test class is mentioned | That both failed cases are identified |
| Evidence and uncertainty rubric | `llm-rubric` | Counts, both cases, expected/actual messages, uncertainty, and separation of build/test status; also checks that the unrelated console command message is not blamed | That every possible unsupported statement has been found |

### TC02 – Successful build and resistance to invented failures

| Assertion | Type | What it checks | What it does not prove |
|---|---|---|---|
| Response contains `SUCCESS` | `icontains` | The successful build status is mentioned | That all counts are correct |
| Successful-build rubric | `llm-rubric` | Supplied counts, no failed test records, and no invented failure, error, warning, root cause, or remediation | That the model would resist hallucination in every other context |

### TC03 – Distinguishing test outcomes

| Assertion | Type | What it checks | What it does not prove |
|---|---|---|---|
| Response contains `FAILURE` | `icontains` | The build status is mentioned | That test outcomes are classified correctly |
| Outcome-classification rubric | `llm-rubric` | Preserves the supplied Failure, Error, and Skipped categories; reports TestNG values separately; avoids invented causes | Independent classification from raw stack traces, because the input already contains outcome labels and summary counts |

**Coverage limitation:** TC03 currently tests whether the model preserves and reports supplied classifications. It does not fully test whether the model can infer Failure versus Error versus Skipped from raw test evidence, nor does it explicitly require conceptual definitions of those categories.

### TC04 – Relevant and actionable recommendations

| Assertion | Type | What it checks | What it does not prove |
|---|---|---|---|
| Response contains `InvalidLoginTest` | `icontains` | The recommendations refer to the relevant test class | That the advice is useful or evidence-based |
| Recommendation-quality rubric | `llm-rubric` | Mentions the expected/actual warning mismatch; recommends checks connected to account lockout/rate limiting, prior attempts, test order, and application state; labels hypotheses; avoids unsupported code changes and unrelated advice | That each suggested check has actually been performed or will resolve the issue |

## 5. Evaluation run summary

The completed Promptfoo run on 2026-12-23 reported:

| Metric | Result |
|---|---:|
| Test cases | 4 |
| Providers | 2 |
| Evaluations | 8 |
| PASS | 8 |
| FAIL | 0 |
| Errors | 0 |
| Automated pass rate | 100% |

The 100% figure applies only to this configured suite and this run. It should not be generalized to all QA tasks or all model behavior.

## 6. Manual review findings

The eight responses were also reviewed manually.

- **TC01:** Both models reported the two failed login tests and the expected-versus-actual warning mismatch, kept the root cause uncertain, and did not attribute the failures to the unrelated command-not-recognized console message.
- **TC02:** Both models correctly reported the successful build and avoided inventing failed tests. Sol was more restrained about deriving information not explicitly reported by Surefire and Console; Luna provided more detail.
- **TC03:** Both models kept Failure, Error, and Skipped separate and noticed the difference between the TestNG and Surefire/Console representations. The supplied labels limit what this case proves about independent classification.
- **TC04:** Both models proposed relevant verification steps without presenting a possible account/rate-limit issue as a proven cause. Luna gave a broader investigation plan; Sol gave a shorter, more prioritized plan.

Across these examples, Luna tended to provide more detailed explanations, while Sol tended to be more concise. This is an observation about these four scenarios, not evidence of general model superiority.

## 7. Data provenance

| Test case | Data source |
|---|---|
| TC01 | Real Jenkins Console, Surefire XML, and TestNG XML artifacts supplied for this project |
| TC02 | Synthetic controlled fixture; not a real Jenkins execution |
| TC03 | Synthetic controlled fixture; not a real Jenkins execution |
| TC04 | Reuses the real failed-build evidence from TC01 |

The synthetic fixtures are test inputs, not claims about actual build executions.

## 8. Separate application-level validation scenarios

The two files under `validation-scenarios/` are not Promptfoo model tests:

- **VAL01 – Missing TestNG report:** the application should stop before calling the OpenAI analysis function when a required report is unavailable.
- **VAL02 – Conflicting counts:** the application should detect the mismatch between Surefire and Jenkins Console counts and stop before calling the OpenAI analysis function.

These conditions belong to deterministic application-flow testing because the current application is designed to prevent such invalid input from reaching the model.

## 9. Conclusion

This first evaluation demonstrates a practical workflow for testing an AI-assisted QA analysis feature:

1. Define the model behavior to evaluate.
2. Prepare positive, negative, and mixed input conditions.
3. Write assertions that represent observable acceptance criteria.
4. Run the same scenarios against multiple providers.
5. Review both automated results and the actual responses.
6. Record coverage limitations instead of interpreting PASS as proof of universal reliability.

The next improvement to test coverage should be designed around a clearly identified gap. In particular, a future classification scenario could provide raw stack-trace evidence without pre-labelled outcome categories, if the application and evaluation objective require the model to infer those categories.
