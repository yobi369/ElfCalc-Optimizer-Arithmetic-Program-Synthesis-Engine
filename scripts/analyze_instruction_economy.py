#!/usr/bin/env python3
"""Replay and decompose instruction costs for a Santa 2026 submission."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from elfcalc.instruction_economy import decompose_instruction_economy
from elfcalc.puzzle import load_puzzles
from elfcalc.submission import load_submission


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--puzzles", type=Path, required=True)
    parser.add_argument("--submission", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    puzzles = load_puzzles(args.puzzles)
    programs = load_submission(args.submission)
    expected = {puzzle.puzzle_id for puzzle in puzzles}
    if set(programs) != expected:
        raise ValueError(
            f"submission IDs mismatch: missing={len(expected - set(programs))}, "
            f"extra={len(set(programs) - expected)}"
        )

    rows = [
        decompose_instruction_economy(puzzle, programs[puzzle.puzzle_id]).to_dict()
        for puzzle in puzzles
    ]
    totals = {
        key: sum(row[key] for row in rows)
        for key in (
            "instruction_count",
            "target_producing_instructions",
            "useful_non_target_intermediates",
            "dead_non_target_intermediates",
            "duplicate_results",
            "mandatory_target_outputs",
            "above_lower_bound",
        )
    }
    report = {
        "puzzle_count": len(puzzles),
        "valid_count": sum(row["valid"] for row in rows),
        "complete_count": sum(row["complete"] for row in rows),
        "totals": totals,
        "puzzles_sha256": sha256(args.puzzles),
        "submission_sha256": sha256(args.submission),
        "highest_overhead_puzzles": sorted(
            rows,
            key=lambda row: (
                -row["above_lower_bound"],
                -row["dead_non_target_intermediates"],
                row["puzzle_id"],
            ),
        )[:50],
        "rows": rows,
    }
    rendered = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "rows"}, indent=2))
    if report["valid_count"] != len(puzzles) or report["complete_count"] != len(puzzles):
        print("AUDIT FAILED: every program must be valid and complete.")
        return 1
    print("AUDIT PASSED: decomposition covers every valid, complete program.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
