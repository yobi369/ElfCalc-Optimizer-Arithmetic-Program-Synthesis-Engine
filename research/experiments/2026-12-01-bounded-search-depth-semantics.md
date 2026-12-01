# Bounded-search depth semantics and prefix-frontier integration

**Status:** source audit only; no search or VM experiment was executed for this note.

## Finding: `max_depth` is an operation budget, not an intermediate-layer budget

In `src/elfcalc/bounded_search.py`, `plan_bounded_beam` expands one operation per outer depth iteration. That operation may either:
- produce a missing target, or
- add a non-target intermediate.

Consequently, `max_depth=4` limits the total number of appended DAG operations. It does not guarantee exploration of four newly synthesized intermediate dependency layers. The default complete-witness helper is capped at two intermediates, while the partial-motif helper defaults to three.

This distinction matters when comparing the search with the dependency-cone experiment contract. A four-operation complete solution may contain fewer than four intermediates, and a four-intermediate cone may require additional target-producing operations beyond four.

## Finding: prefix tracing is not yet a search seed

`replay_prefix` in `src/elfcalc/dependency_cone.py` now returns:
- the exact post-boundary register tuple;
- historical values seen before and through the boundary;
- pre-write operand values and the previous destination value for each instruction.

The bounded search still accepts only `starting_values`, `targets`, and `value_limit`. It does not accept a `PrefixFrontier`, its historical-value set, or a remaining target set. Therefore the exact post-instruction-44 frontier can be reconstructed by the tracing primitive, but it is not yet wired into depth-3/4 continuation search.

## Required next implementation boundary

1. Reconstruct the post-instruction-44 frontier from the exact original program and puzzle.
2. Keep live register values distinct from historical values: only live values can be operands for continuation operations; historical values count only toward already-produced target coverage.
3. Define intermediate depth separately from total emitted operation count. Track each synthesized non-target node's dependency depth from the frontier, and allow target-producing leaves after the selected intermediate depth.
4. Search joint DAGs so one shared node can support multiple missing targets.
5. Schedule each candidate from the actual frontier registers, then perform complete continuation replay and full-program validation.
6. Compare instruction count, peak register pressure, value-limit compliance, and exact target coverage. Preserve the incumbent unless a strict full-replay improvement is proven.

## Verification boundary

The prefix-tracing source and regression-test files have been committed and fetched back from GitHub. The regression tests have **not** been executed. No exact instruction-44 frontier, depth-3/4 candidate, register-pressure result, or improved score is claimed by this note.
