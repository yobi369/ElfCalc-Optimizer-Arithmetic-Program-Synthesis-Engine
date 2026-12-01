# Cross-puzzle target-difference scan on high-cost rows

**Date:** 2026-12-01  
**Candidate CSV SHA-256:** `90f68edb0ebef9c7f2c1839dbc0935cabc13066c60f3de989e0320d49b5d2f36`  
**Puzzle dataset SHA-256:** `b0c70d849eca078a0e1cf9a4f7b47fd40b7435663f6f84de6725f84724500428`

## Question

The `scored_0762` investigation found two exact differences between required targets already computed inside its 273-instruction program. Are these bridges an isolated coincidence, or do they recur in other high-intermediate-cost programs?

## Method

Selected the five high-cost rows highlighted by the full-portfolio dependency audit:

- `scored_0762` — 31 targets, 273 instructions
- `scored_0728` — 29 targets, 255 instructions
- `scored_0808` — 28 targets, 246 instructions
- `scored_0002` — 28 targets, 245 instructions
- `scored_0312` — 28 targets, 245 instructions

For each row:
1. replayed the candidate program using the puzzle's starting values and operation/value-limit rules;
2. enumerated every unordered pair of required targets;
3. calculated each positive pairwise difference;
4. checked whether that exact difference appeared as a computed program value;
5. checked register-version dependency edges to determine whether the bridge was consumed by a later instruction in a target-producing dependency cone.

This covers 2,005 target pairs across the five selected rows.

## Results

| Puzzle | Targets | Program instructions | Exact target differences found | Live bridges |
|---|---:|---:|---:|---:|
| scored_0762 | 31 | 273 | 2 | 2 |
| scored_0728 | 29 | 255 | 8 | 8 |
| scored_0808 | 28 | 246 | 2 | 2 |
| scored_0002 | 28 | 245 | 5 | 5 |
| scored_0312 | 28 | 245 | 7 | 7 |
| **Total** | **144** | **1,264** | **24** | **24** |

All 24 matching differences were live: each bridge value was consumed by at least one later instruction in the dependency ancestry of required target outputs. This is not merely a scan of unused intermediate values.

## Interpretation

The signal generalizes across these five high-cost examples. Existing programs frequently construct exact differences between required outputs, then use those differences as arithmetic components in later target construction.

This suggests a new optimization primitive: **target-pair difference factoring**. Rather than optimizing each target independently, treat a target pair as a coupled construction:
- build one target;
- construct a compact bridge to a second target;
- use the bridge to complete the second target;
- compare that joint construction against independent target cones.

The key search opportunity is to reduce the bridge's own construction cone or to discover a cheaper shared representation of the pair. The bridge's presence alone does not imply it is cheap or that the overall program can be shortened.

## Limits and next experiment

- These are the five highest-cost examples selected from the existing diagnostic, not a random sample of all 1,000 rows.
- A live bridge is not automatically an optimization. The difference may itself be expensive.
- This scan reports no changed program, no instruction-count reduction, and no new Kaggle score.
- The next step is to trace the dependency cone for each of the 24 bridges, rank them by bridge-cone cost and shared ancestry, then run bounded algebraic rewrites on the best candidates. Any replacement must pass exact VM replay and register-limit validation before acceptance.

The 130,974-instruction portfolio remains unchanged.
