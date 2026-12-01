# Depth-3/4 Joint Synthesis: Source Audit and Experiment Contract

Date: 2026-12-01
Branch: `research/instruction-economy-decomposition`
Status: implementation target defined; no new synthesis run or score improvement is claimed.

## Why this is the next attack

The current value-DAG planner in `src/elfcalc/shared_intermediate.py` already has:
- one-operation frontier recipes;
- inverse target equations to identify useful intermediates;
- a two-intermediate chain search;
- a two-independent-intermediate cooperation search;
- Pareto filtering over local instruction cost, estimated peak liveness, and target yield.

The lowering stage in `src/elfcalc/register_schedule.py` topologically reorders operations, estimates peak live values, allocates 48 registers, and performs exact VM replay.

Therefore the requested depth-3/4 experiment should extend this architecture, not build a parallel solver that duplicates its trusted machinery.

## Important distinction: depth

For this experiment, depth means the number of newly synthesized non-target dependency layers between the current frontier and a target. A depth-3 candidate has a path of three newly created intermediates before target closure; depth-4 has four. Existing frontier values are depth zero. A target produced along the way is a terminal reward, not a reusable non-target layer unless another target explicitly depends on it.

## Required search shape

1. Freeze the exact value frontier after replaying the incumbent prefix through instruction 44. Capture operand values before every destination write, including in-place source/destination aliases.
2. Build a canonical exact one-operation recipe frontier from the frozen values. Reject non-positive, over-limit, duplicate-frontier, and non-exact-division results.
3. Extend the current inverse-target join to bounded depth 3 and 4. Work backward from each uncovered target through legal inverse equations, then join those required values against forward-reachable recipe layers. Do not enumerate every unrestricted expression tree.
4. Search *jointly*: score a candidate dependency DAG by the number of distinct uncovered targets it unlocks, not by isolated target path length. Deduplicate equal result values while retaining enough provenance to reconstruct valid operand dependencies.
5. Keep a Pareto set over at least (new instruction count, number of targets unlocked, peak live values, maximum intermediate value). Do not collapse incomparable candidates to one scalar score before scheduling.
6. Lower each surviving DAG with the existing register scheduler, but add a bounded alternative-order search around ready nodes. Rank by actual allocated peak registers and instruction count, not only the planner's pre-schedule estimate.
7. Independently replay every lowered program from the original puzzle start state. Reject any candidate that misses a target, violates exact division, exceeds the puzzle value limit, exceeds 48 registers, or is not strictly shorter than the incumbent.

## Critical correctness checks

- Replay instruction 44 inclusively before taking the frontier.
- Read both operands from the pre-instruction register state before writing the destination.
- Preserve all downstream uses of any replaced cone.
- Never treat a value merely present in a historical register as live; track value versions and future uses.
- The official machine's 48 registers are fixed; a candidate cannot assume extra scratch space.
- A local planner estimate is not a VM validation result.

## Experiment report fields

For every tested puzzle and candidate, record:
- puzzle ID and input fingerprint;
- incumbent instruction count;
- prefix boundary and exact frontier fingerprint;
- maximum synthesis depth (3 or 4);
- number of forward recipes and inverse joins considered;
- candidate DAG node count and distinct target yield;
- estimated and actual peak live registers;
- scheduled instruction count;
- exact replay validity, target coverage, and maximum value;
- instruction delta against incumbent;
- deterministic seed/order settings (if any).

## Acceptance gate

The incumbent remains untouched unless the complete candidate:
1. exactly replays from the original initial state;
2. covers 100% of targets;
3. stays within the puzzle's value limit and 48-register limit;
4. preserves all required downstream dependencies;
5. strictly reduces instruction count.

A depth-3/4 search that finds no improvement is still a valid negative experiment if its frontier, bounds, and search accounting are recorded. No leaderboard claim follows from a local improvement.
