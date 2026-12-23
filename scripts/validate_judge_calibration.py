#!/usr/bin/env python3
"""Validate Promptfoo Judge decisions against testcase human_reference labels."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    if len(sys.argv) != 2:
        fail("Usage: python scripts/validate_judge_calibration.py <promptfoo-results.json>")

    result_path = Path(sys.argv[1])
    if not result_path.is_file():
        fail(f"Results file not found: {result_path}")

    try:
        payload = json.loads(result_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"Could not read valid JSON results: {exc}")

    # Promptfoo's v3 export wraps individual rows in results.results.
    # Keep compatibility with exports that expose results as a plain list.
    results_container = payload.get("results")
    if isinstance(results_container, dict):
        rows = results_container.get("results")
    else:
        rows = results_container

    if not isinstance(rows, list):
        fail("Unexpected Promptfoo JSON: expected 'results' or 'results.results' array.")

    expected_ids = {"TC01", "TC02", "TC03", "TC04"}
    scenario_labels = defaultdict(list)
    counts = Counter()
    mismatches = []

    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            fail(f"Result #{index}: expected an object.")

        testcase = row.get("testCase") or row.get("testcase") or {}
        metadata = testcase.get("metadata") or row.get("metadata") or {}
        testcase_id = metadata.get("testcase_id")
        human_reference = metadata.get("human_reference")
        grading_result = row.get("gradingResult") or row.get("grading_result") or {}
        judge_pass = grading_result.get("pass")

        if testcase_id not in expected_ids:
            fail(f"Result #{index}: missing or unknown metadata.testcase_id: {testcase_id!r}")
        if human_reference not in {"PASS", "FAIL"}:
            fail(f"{testcase_id}: invalid human_reference: {human_reference!r}")
        if not isinstance(judge_pass, bool):
            fail(f"{testcase_id}: gradingResult.pass is missing or is not boolean.")

        scenario_labels[testcase_id].append(human_reference)
        expected_pass = human_reference == "PASS"
        judge_label = "PASS" if judge_pass else "FAIL"
        counts[(human_reference, judge_label)] += 1

        if judge_pass != expected_pass:
            mismatches.append(
                f"{testcase_id}: human={human_reference}, Judge={judge_label}"
            )

        print(
            f"{testcase_id}: human={human_reference}, Judge={judge_label}, "
            f"match={'YES' if judge_pass == expected_pass else 'NO'}"
        )

    if len(rows) != 8:
        fail(f"Expected exactly 8 calibration results; received {len(rows)}.")
    if set(scenario_labels) != expected_ids:
        fail(f"Expected TC01-TC04; found scenario IDs: {sorted(scenario_labels)}.")

    for testcase_id, labels in scenario_labels.items():
        if Counter(labels) != Counter({"PASS": 1, "FAIL": 1}):
            fail(
                f"{testcase_id}: expected one human PASS and one human FAIL reference; "
                f"found {labels}."
            )

    tp = counts[("PASS", "PASS")]
    fn = counts[("PASS", "FAIL")]
    tn = counts[("FAIL", "FAIL")]
    fp = counts[("FAIL", "PASS")]
    accuracy = (tp + tn) / len(rows)

    print("\nJudge calibration confusion matrix (positive class = PASS)")
    print(f"TP={tp}  TN={tn}  FP={fp}  FN={fn}")
    print(f"Accuracy={accuracy:.3f}")

    if mismatches:
        fail("Judge disagreed with human references:\n" + "\n".join(mismatches))

    print("SUCCESS: all 8 Judge decisions match their human reference labels.")


if __name__ == "__main__":
    main()
