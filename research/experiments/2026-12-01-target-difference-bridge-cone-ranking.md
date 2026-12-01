# Target-difference bridge dependency-cone ranking

**Date:** 2026-12-01  
**Candidate CSV SHA-256:** `90f68edb0ebef9c7f2c1839dbc0935cabc13066c60f3de989e0320d49b5d2f36`  
**Puzzle dataset SHA-256:** `b0c70d849eca078a0e1cf9a4f7b47fd40b7435663f6f84de6725f84724500428`

## Result

The five-puzzle scan found 24 live target-difference bridges. We traced each bridge's register-version dependency cone, counting the bridge-producing instruction and all of its transitive instruction ancestors.

- Minimum bridge cone: **28 instructions**
- Median bridge cone: **47 instructions**
- Maximum bridge cone: **100 instructions**
- Mean bridge cone: **49.96 instructions**

The smallest cone belongs to `scored_0728`.

## Best current optimization candidate: scored_0728

Required targets:
- 271,288,047,493,877,041
- 327,437,141,067,934,491

Their exact difference is:

`56,149,093,574,057,450`

The candidate constructs this bridge at program step 65 (1-based ordinal) and consumes it at step 75 to produce the second target:

`56,149,093,574,057,450 + 271,288,047,493,877,041 = 327,437,141,067,934,491`

The bridge is constructed as:

`37,184,830,181,495 × 1,510 = 56,149,093,574,057,450`

The first factor is itself formed immediately before the bridge:
- `37,184,830,181,488 + 7 = 37,184,830,181,495`
- `37,184,830,181,488 = 19,207,040,383 × 1,936`

The bridge's full dependency cone contains 28 instructions. This is the smallest bridge cone in the five-puzzle sample, making it the first candidate for bounded algebraic rewriting.

## Bridge-cone sizes by puzzle

| Puzzle | Bridge cone sizes (instructions) |
|---|---|
| scored_0762 | 41, 47 |
| scored_0728 | 28, 100, 81, 47, 45, 46, 44, 43 |
| scored_0808 | 66, 62 |
| scored_0002 | 42, 41, 51, 35, 49 |
| scored_0312 | 39, 58, 31, 52, 53, 48, 50 |

## Next experiment

Try alternate constructions of the `scored_0728` bridge:
1. Search for a shorter exact construction of `37,184,830,181,495` from values already available before program step 65.
2. Search alternate factorizations of the bridge value under the puzzle's value limit.
3. Search a coupled construction of both target outputs, not merely an isolated bridge.
4. Replay the complete program with 48-register constraints after any rewrite.

A lower bridge-cone count alone is not sufficient: it must lower the complete program instruction count after scheduling and exact replay.

## Status

This report prioritizes a concrete rewrite target. It does not claim a shorter program or an improved score. The 130,974-instruction portfolio remains unchanged.
