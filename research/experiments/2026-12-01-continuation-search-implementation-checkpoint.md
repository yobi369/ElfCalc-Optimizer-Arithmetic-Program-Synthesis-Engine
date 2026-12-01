# Continuation-search implementation checkpoint

**Status:** implementation committed; execution and full-puzzle replay pending.

## Implemented

- `src/elfcalc/continuation_search.py` adds a separate continuation planner.
- Frontier values begin at dependency depth zero.
- A synthesized non-target value receives depth `1 + max(depth(left), depth(right))`.
- `max_intermediate_depth=3` and `=4` therefore represent actual dependency layers, not a total operation budget.
- Target-producing operations are emitted as terminal leaves and do not consume intermediate depth.
- Multiple intermediate nodes may be added at a layer; the same node can support multiple target leaves, preserving shared-DAG structure.
- Search is deterministic and bounded by intermediate-node, per-state recipe, state-expansion, and candidate budgets.
- Every proposal is ranked only after attempting independent scheduler allocation/replay under the available scheduling policies.

## Alternative scheduling

`register_schedule.py` now exposes four deterministic orderings:
- `balanced`
- `free_registers`
- `target_first`
- `reverse_stable`

`schedule_value_dag_alternatives` returns distinct schedules that each pass the scheduler's internal VM replay. This compares ordering alternatives for compact starting-value frontiers.

## Important integration gaps

This is not yet an end-to-end replacement for the instruction-44 prefix:
- The exact original puzzle and incumbent program have not been replayed to obtain the post-instruction-44 register snapshot.
- The new continuation planner accepts a collection of live values, not the full sparse 48-register snapshot. Its current scheduler compacts those values into a fresh register bank. A suffix intended to append to the original prefix still needs a sparse-register-aware allocator that preserves the prefix's register positions.
- Historical values are not used as operands; only live values are passed to the planner. The caller must separately retain historical target coverage.
- Target-producing operations are treated as terminal leaves; a target value used as an intermediate for another target is not yet explored.
- The new tests and existing test suite have not been run in this environment.

## Required acceptance experiment

For the exact puzzle/program pair:
1. Replay the original program through instruction 44 inclusively and retain all 48 registers, historical seen values, and pre-write trace.
2. Derive the missing target set from historical coverage.
3. Run the continuation planner at intermediate depths 3 and 4 with recorded search budgets and deterministic seeds/order.
4. Preserve multiple Pareto candidates across instruction count and physical register pressure.
5. Lower each DAG using sparse-register-aware schedule alternatives, append the suffix to the untouched prefix, and validate the complete program from the original puzzle.
6. Compare complete instruction count with the 130,974 portfolio incumbent. Keep the incumbent unless a complete, exact, strict improvement is proven.

No frontier, candidate score, or improvement is claimed in this checkpoint.
