# Backward factor-frontier reconnaissance: scored_0762

**Date:** 2026-12-01  
**Puzzle dataset SHA-256:** `b0c70d849eca078a0e1cf9a4f7b47fd40b7435663f6f84de6725f84724500428`  
**Puzzle:** `scored_0762`  
**Scope:** exact integer factor structure of the 31 required targets. This is a reconnaissance experiment, not a solver result.

## Why this follows the bridge test

The direct one-operation bridge test found no target reachable from any pair of current starting values or target values. We therefore shift the backward search boundary: instead of looking only for existing targets as operands, inspect factor anchors that could be shared by several targets.

## Repeated divisor signals

Across the 465 unordered target pairs, the target set contains repeated small divisors. Counting each proper divisor once per target, the most common shared anchors are:

| Divisor | Targets containing it |
|---:|---:|
| 2 | 16 |
| 4 | 9 |
| 3 | 8 |
| 13 | 8 |
| 7 | 5 |
| 9 | 5 |
| 11 | 4 |
| 19 | 4 |
| 26 | 4 |
| 5 | 3 |
| 6 | 3 |
| 21 | 3 |
| 27 | 3 |
| 52 | 3 |

The most common prime factors are 2 (16 targets), 13 (8), 3 (8), 7 (5), 19 (4), 11 (4), and 5 (3).

## Search implication

The repeated divisors are **candidate arithmetic anchors**, not proof that the solver can cheaply construct them. A useful backward frontier should retain factor pairs `(d, target/d)` for exact divisors, but rank them by:

1. whether the divisor or quotient is already available in the current shared DAG;
2. whether the same divisor occurs across several targets;
3. the estimated construction cost of both operands;
4. whether the resulting DAG can be scheduled within 48 registers without duplicating values.

In particular, test whether the small repeated anchors can be constructed once and reused across target cones. Do not assume that a frequent divisor is cheap: the starting values are 699 and 1405, so each candidate anchor still needs a valid construction.

## Next experiment

Build a bounded backward factor frontier for all 31 targets, intersect the resulting operand candidates across targets, and compare the union cost against the current 12-node universal dependency core. Then search exact construction paths for the highest-coverage anchors and replay every proposed replacement.

## Limits

This report does not establish that any factor anchor is constructible, does not alter the 273-instruction incumbent row, and does not claim a score improvement. The public report intentionally omits the raw puzzle CSV and program instructions.
