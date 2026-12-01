# Fringe rewrite attack: scored_0728 target-difference bridge

**Date:** 2026-12-01  
**Candidate:** 130,974 mixed-source portfolio  
**Puzzle:** scored_0728  
**Puzzle dataset SHA-256:** `b0c70d849eca078a0e1cf9a4f7b47fd40b7435663f6f84de6725f84724500428`  
**Candidate CSV SHA-256:** `90f68edb0ebef9c7f2c1839dbc0935cabc13066c60f3de989e0320d49b5d2f36`

## Exact local structure

Starting values are 274 and 1510. The candidate row has 255 instructions and 29 targets.

The coupled target pair is:
- A = 271,288,047,493,877,041
- B = 327,437,141,067,934,491
- B − A = 56,149,093,574,057,450

The current program builds the difference bridge at step 65 and uses it at step 75:
- step 62: 19,207,040,383 × 1,936 = 37,184,830,181,488
- step 63: 8 − 1 = 7
- step 64: 37,184,830,181,488 + 7 = 37,184,830,181,495
- step 65: 37,184,830,181,495 × 1,510 = 56,149,093,574,057,450
- step 75: 56,149,093,574,057,450 + 271,288,047,493,877,041 = 327,437,141,067,934,491

## Fringe search: alternate construction of the multiplier

At the point immediately before step 64, the 48-register machine has 41 distinct live values. Exhaustive exact one-operation search over those live values found only the existing construction of 37,184,830,181,495:
`37,184,830,181,488 + 7`.

A bounded two-operation search over the same live-value set found no genuinely shorter alternative. Apparent matches either reproduce the same addition or introduce an extra operation and a larger temporary value.

The multiplier itself factors as:
`37,184,830,181,495 = 5 × 159,833 × 46,529,603`.

None of the live register values at that point is a nontrivial divisor of this multiplier. Therefore no immediate one-operation factor split is available from the current live state.

## What this says — and does not say

This local attack did **not** improve the program. It rules out only a narrow family of rewrites from the exact live values at this program point. It does not rule out:
- rebuilding an earlier shared ancestor differently;
- reordering the target pair and constructing the bridge from a different anchor;
- replacing the two target cones jointly;
- changing the global register schedule to expose a better operand set.

## Next, more radical move

Do not keep optimizing the multiplier in isolation. Attack the upstream value `19,207,040,383` and its dependency cone, then compare a coupled synthesis of both target outputs against the existing 75-step prefix. Also test reversing the pair: build B first, then subtract the bridge to obtain A. Every candidate must pass exact replay, value-limit checks, and the 48-register constraint.

## Status

No instruction reduction was found. The 255-instruction row and 130,974 portfolio remain unchanged. This is a negative local search result, not a score claim.
