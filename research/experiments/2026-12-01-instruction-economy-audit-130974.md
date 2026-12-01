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

The 104,076-instruction gap above the one-new-target-per-instruction lower bound is entirely classified as non-target intermediates that feed, through register-version dependencies, into first-time target-producing instructions. This does **not** establish that those intermediates are individually optimal or irreducible.

## Per-puzzle prioritisation

The per-puzzle diagnostic summary is available in [instruction-economy-per-puzzle.json](2026-12-01-instruction-economy-per-puzzle.json). It contains aggregate counts and ranked puzzle IDs only; it does not publish raw puzzle values or program instructions.

- Mean program length: **130.97** instructions; median: **117**.
- Mean intermediate cost: **3.689** per missing target; median: **2.967**.
- The highest intermediate cost per missing target is `scored_0762`: **242** intermediates for **31** missing targets (**7.806** per target).
- Other high-cost cases include `scored_0728` (226 / 29), `scored_0808` (218 / 28), `scored_0002` (217 / 28), and `scored_0312` (217 / 28).
- The largest absolute intermediate counts are `scored_0051` (245), `scored_0218` (244), `scored_0321` (243), and `scored_0762` (242).

These are research priorities, not proof that a given puzzle has a known shorter construction. High ratios can reflect arithmetic difficulty, poor sharing, or both.

## Interpretation and limitations

1. The candidate passes exact replay and completes every target for the pinned puzzle file.
2. The decomposition is a diagnostic of this candidate, not a proof of global optimality.
3. The candidate is a mixed-source portfolio reconstructed from public reference artifacts; it is not an original solver result and has not been submitted to Kaggle.
4. This audit does not establish a leaderboard rank or a new competition record.
5. Raw Kaggle competition data remains excluded from this public repository in accordance with the repository data-handling policy.

## Next research direction

Start with the highest-cost cases, especially `scored_0762`, `scored_0728`, `scored_0808`, and `scored_0002`. Inspect their dependency DAGs and arithmetic structure for reusable subexpressions, then test construction and register-scheduling alternatives. Every proposed replacement must preserve exact replay and all targets; accept it only when the instruction count decreases. Run the complete 1,000-puzzle validation after assembling any improved portfolio.
