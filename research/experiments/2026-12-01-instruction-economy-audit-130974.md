# Instruction-economy audit: 130,974 candidate

**Date:** 2026-12-01  
**Candidate:** recovered mixed-source public-reference portfolio; not an official Kaggle submission.  
**Scope:** exact replay and register-version dependency decomposition over the 1,000 rows in the pinned Santa 2026 puzzle file.

## Input integrity

| Input | SHA-256 |
|---|---|
| `puzzles.csv` | `b0c70d849eca078a0e1cf9a4f7b47fd40b7435663f6f84de6725f84724500428` |
| Candidate submission CSV | `90f68edb0ebef9c7f2c1839dbc0935cabc13066c60f3de989e0320d49b5d2f36` |

The raw competition CSV is intentionally not committed to this public repository. See [DATASETS.md](../../DATASETS.md).

## Replay result

- Puzzle rows: **1,000**
- Submission rows: **1,000**
- Total instructions: **130,974**
- Valid programs: **1,000 / 1,000**
- Complete programs: **1,000 / 1,000**

## Instruction decomposition

| Category | Count |
|---|---:|
| First-time target-producing instructions | 26,898 |
| Useful non-target intermediates (dependency ancestors of target producers) | 104,076 |
| Dead non-target intermediates | 0 |
| Duplicate results | 0 |
| Mandatory target outputs / lower bound | 26,898 |
| Instructions above lower bound | 104,076 |

The 104,076-instruction gap above the one-new-target-per-instruction lower bound is entirely classified as non-target intermediates that feed, through register-version dependencies, into first-time target-producing instructions. This does **not** establish that those intermediates are individually optimal or irreducible; it identifies the part of the current programs that must be attacked through better shared arithmetic construction, reuse, and register scheduling.

## Interpretation and limitations

1. The candidate passes exact replay and completes every target for the pinned puzzle file.
2. The decomposition is a diagnostic of this candidate, not a proof of global optimality.
3. The candidate is a mixed-source portfolio reconstructed from public reference artifacts; it is not an original solver result and has not been submitted to Kaggle.
4. This audit does not establish a leaderboard rank or a new competition record.
5. Raw Kaggle competition data remains excluded from this public repository in accordance with the repository data-handling policy.

## Next research direction

Prioritize reducing the **104,076 useful non-target intermediate instructions** while preserving exact replay. Measure improvements against the same pinned puzzle SHA-256 and candidate SHA-256, and rerun full validation after every candidate change.
