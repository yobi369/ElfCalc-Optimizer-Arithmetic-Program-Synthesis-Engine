# Target-difference bridge experiment: scored_0762

**Date:** 2026-12-01  
**Candidate:** 130,974 mixed-source portfolio, row `scored_0762`  
**Puzzle:** `scored_0762`  
**Puzzle data SHA-256:** `b0c70d849eca078a0e1cf9a4f7b47fd40b7435663f6f84de6725f84724500428`  
**Candidate CSV SHA-256:** `90f68edb0ebef9c7f2c1839dbc0935cabc13066c60f3de989e0320d49b5d2f36`

## Recovery and exact replay

The exact candidate was recovered from the user's Library; no re-upload was needed. Its hash matches the recorded artifact. The `scored_0762` row contains 273 instructions. Replaying the row from starting registers 0=699 and 1=1405 succeeds for all 273 instructions, and its computed value set contains all 31 required targets from the pinned puzzle data. All values remain within the puzzle's value limit.

## New experiment: target-pair differences as hidden bridges

For every unordered pair among the 31 targets (465 pairs), compute the positive difference and test whether that exact difference is already present in the candidate's computed value set.

**Result: 2 of 465 target-pair differences already exist as candidate intermediates.**

| Target pair relation | Difference | First produced at instruction |
|---|---:|---:|
| 616895069948330195 − 608478783647260341 | 8416286301069854 | 115 |
| 694185342751194814 − 633642967460268532 | 60542375290926282 | 205 |

The first is directly used: instruction 116 subtracts the difference produced at instruction 115 from target 616895069948330195 to produce target 608478783647260341. This confirms the candidate already contains at least one cross-target difference bridge.

The second difference is also present, but this reconnaissance does not yet establish whether it is used to produce the paired target or whether its construction can be shortened.

## Why this matters

The earlier target-pair single-operation test only asked whether one target could be produced directly from two existing starting/target values. This experiment asks a different question: does the current program already construct a value equal to the difference between two required targets? Such values can reveal shared structure that is invisible in a target-only operand scan.

## Next action

Trace the full dependency cones of both difference bridges. For each bridge:
1. determine whether it is an ancestor of one or both target outputs;
2. identify the bridge's exclusive dependency cone and its shared ancestors;
3. search for a shorter construction of the difference using values already available at the point of use;
4. test whether an alternate target order makes the bridge reusable earlier;
5. replay and compare instruction count and 48-register scheduling before accepting any replacement.

## Status

This is a verified structural finding, **not an instruction-count improvement**. The 130,974 portfolio and 273-instruction puzzle row remain unchanged. No official leaderboard score or record is claimed.
