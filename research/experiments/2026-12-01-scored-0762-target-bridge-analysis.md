# Fringe experiment: target-bridge analysis for scored_0762

**Date:** 2026-12-01  
**Puzzle:** `scored_0762`  
**Puzzle dataset SHA-256:** `b0c70d849eca078a0e1cf9a4f7b47fd40b7435663f6f84de6725f84724500428`  
**Scope:** arithmetic relationships among the puzzle's starting values and required targets only. This is a structural diagnostic, not a solver run or score improvement.

## Hypothesis

Some expensive target dependency cones may be shortened by using other required targets (or initial values) as arithmetic bridges. If target A and target B have a direct arithmetic relationship to target C, C might be built with less new work once A and B exist.

## Exact puzzle profile

- Starting values: `[699, 1405]`
- Required targets: 31
- Value limit: `999537853874673718`
- Existing 130,974 portfolio program: 273 instructions
- Existing dependency audit: 242 useful non-target intermediates, 12 nodes shared by every target cone, and 84 target-local non-target ancestors.

## Results

Tested every unordered pair drawn from the two starting values and all 31 targets, using the supported exact positive-integer operations:

- addition;
- positive subtraction;
- multiplication, restricted to values at or below the puzzle limit;
- exact division in either direction.

**No pair produced any of the 31 required targets in one operation.** This includes pairs involving starting values, not just target-to-target pairs.

Among the 465 unordered target pairs, the greatest common divisor distribution begins:

| GCD | Pair count |
|---:|---:|
| 1 | 281 |
| 2 | 78 |
| 4 | 29 |
| 13 | 19 |
| 3 | 14 |
| 19 | 5 |
| 9 | 5 |
| 11 | 5 |
| 7 | 4 |

The relatively sparse common-factor structure and absence of direct arithmetic bridges indicate that a simple target-pair closure is unlikely to be the breakthrough for this puzzle.

## What we try next

1. **Backward factor frontiers:** for each target, enumerate exact factor pairs and subtraction/addition decompositions under the value limit.
2. **Cross-cone signatures:** compare the backward frontiers of multiple targets to identify reusable hidden values, not just target values.
3. **Shared-core discovery:** prioritize intermediate values that appear in many target frontiers; these are candidates for replacing or compressing the existing 12-node universal core.
4. **Target-local search:** once the shared core is fixed, search each of the 84 target-local intermediate chains for a shorter construction.
5. **Exact replay:** any candidate must be scheduled into 48 registers and independently replayed before it can replace the incumbent row.

## Interpretation and limits

This negative result rules out only **one-operation bridges among the current starting values and targets**. It does not rule out multi-step bridges, shared hidden intermediates, algebraic rewrites, or a better global construction. It does not prove any existing instruction is optimal.

The 130,974 portfolio remains unchanged. No new candidate score is claimed, and the puzzle CSV is not copied into this public report.
