#!/usr/bin/env python3
"""Validate Promptfoo Judge decisions against testcase human_reference labels."""

import json
import sys
from collections import Counter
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

    rows = payload.get("results")
    if not isinstance(rows, list):
        fail("Unexpected Promptfoo JSON: top-level 'results' array is missing.")

    expected_ids = {"TC01", "TC02", "TC03", "TC04"}
    seen = set()
    counts = Counter()
    mismatches = []

    for index, row in enumerate(rows, start=1):
        testcase = row.get("testCase") or {}
        metadata = testcase.get("metadata") or row.get("metadata") or {}
        testcase_id = metadata.get("testcase_id")
        human_reference = metadata.get("human_reference")
        grading_result = row.get("gradingResult") or {}
        judge_pass = grading_result.get("pass")

        if testcase_id not in expected_ids:
            fail(f"Result #{index}: missing or unknown metadata.testcase_id: {testcase_id!r}")
        if testcase_id in seen:
            fail(f"Duplicate calibration result for {testcase_id}.")
        seen.add(testcase_id)

        if human_reference not in {"PASS", "FAIL"}:
            fail(f"{testcase_id}: invalid human_reference: {human_reference!r}")
        if not isinstance(judge_pass, bool):
            fail(f"{testcase_id}: gradingResult.pass is missing or is not boolean.")

        expected_pass = human_reference == "PASS"
        counts[(human_reference, "PASS" if judge_pass else "FAIL")] += 1

        if judge_pass != expected_pass:
            mismatches.append(
                f"{testcase_id}: human={human_reference}, Judge={'PASS' if judge_pass else 'FAIL'}"
            )

        print(
            f"{testcase_id}: human={human_reference}, "
            f"Judge={'PASS' if judge_pass else 'FAIL'}, "
            f"match={'YES' if judge_pass == expected_pass else 'NO'}"
        )

    if len(rows) != 8 or len(seen) != 4:
        fail(
            f"Expected 8 results (4 unique scenario IDs, positive and negative each); "
            f"received {len(rows)} results for {len(seen)} unique IDs."
        )

    # Each scenario must contain one human PASS and one human FAIL reference.
    # Metadata does not identify polarity separately, so validate the aggregate labels.
    human_labels = Counter()
    for row in rows:
        metadata = (row.get("testCase") or {}).get("metadata") or row.get("metadata") or {}
        human_labels[metadata.get("human_reference")] += 1
    if human_labels != Counter({"PASS": 4, "FAIL": 4}):
        fail(f"Expected four PASS and four FAIL human references; got {dict(human_labels)}.")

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
