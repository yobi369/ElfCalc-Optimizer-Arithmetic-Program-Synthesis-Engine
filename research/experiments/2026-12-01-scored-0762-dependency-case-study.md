# Dependency case study: highest-ratio puzzle

**Date:** 2026-12-01  
**Puzzle:** `scored_0762` (identifier only; raw puzzle inputs are not published)  
**Candidate:** pinned 130,974-instruction mixed-source reference portfolio.

## Exact scope

The selected row has **31 missing targets** and a **273-instruction** program. Exact replay succeeded. The instruction-economy audit classified **242** instructions as useful non-target intermediates, with no dead or duplicate instructions.

The register-version dependency graph was then traced backward from each first-time target producer:

| Measure | Result |
|---|---:|
| Target dependency cones | 31 |
| Smallest individual target cone | 23 instructions |
| Median individual target cone | 52 instructions |
| Mean individual target cone | 55.35 instructions |
| Largest individual target cone | 100 instructions |
| Program nodes used by every target cone | 12 |
| Program nodes used by at least two target cones | 158 |
| Program nodes used by exactly one target cone | 115 (31 target outputs + 84 non-target ancestors) |

The 12 nodes common to every target cone form a shared arithmetic core. Of the 115 nodes used by exactly one target cone, 31 are the required target-producing instructions and 84 are non-target ancestors; those 84 target-local intermediates are the clearest first candidates for construction improvement. The 158 nodes reused by multiple cones are where any replacement must preserve or improve sharing.

## What this changes in the search plan

A blanket rewrite of the full 273-instruction program is not the right first experiment. Use a two-level strategy:

1. **Protect the shared core.** Treat the 12 all-target ancestors as a baseline subgraph. A candidate replacement must not accidentally duplicate or destroy their reuse.
2. **Attack the tails.** For each target, search for a shorter exact expression using the current shared core and already-produced target values as anchors. Compare replacement cost with the current target's dependency cone, not just the final one-instruction target emission.
3. **Measure cross-target effects.** A locally shorter expression is not automatically better if it forces a new shared intermediate. Recompute the union of all target cones after each replacement.
4. **Schedule only after DAG improvement.** Keep value-level construction separate from register allocation, then run exact VM replay and the complete target-coverage check.

## Limits

This is a structural analysis of one row in the pinned candidate, not a proof of an optimal program. Dependency-cone size counts ancestors in the current program; it does not establish the minimum number of operations needed to produce a target. The candidate remains a mixed-source public-reference portfolio and has not been submitted to Kaggle.

## Reproduction

Use the pinned puzzle and candidate SHA-256 values in [the full instruction-economy audit](2026-12-01-instruction-economy-audit-130974.md). The raw competition puzzle file and full candidate program are intentionally not copied into this report.
