"""Depth-layered continuation search from a reconstructed live frontier.

This is a proposal generator. It deliberately separates intermediate dependency
depth from the number of target-producing leaves. Callers must lower, schedule,
and replay proposals against the original VM before accepting them.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .bounded_search import _cached_pair_recipes
from .register_schedule import (
    estimate_peak_live_values,
    schedule_value_dag_alternatives,
    schedule_value_dag_frontier_alternatives,
)
from .shared_intermediate import PlannedOperation, SharedIntermediatePlan


@dataclass(frozen=True, slots=True)
class _ContinuationState:
    available: frozenset[int]
    operations: tuple[PlannedOperation, ...]
    value_depth: tuple[tuple[int, int], ...]
    intermediate_count: int

    def depths(self) -> dict[int, int]:
        return dict(self.value_depth)


def _proposal_rank(
    operations: tuple[PlannedOperation, ...],
    covered: frozenset[int],
    starts: tuple[int, ...],
    value_limit: int,
    complete: bool,
    frontier_registers: tuple[int | None, ...] | None = None,
) -> tuple:
    try:
        peak = estimate_peak_live_values(operations, starts)
        # Each ordering is independently allocated and VM-replayed. This is
        # Sparse-frontier mode preserves the original physical register layout;
        # the complete prefix-plus-suffix program must still be replayed by caller.
        if frontier_registers is None:
            schedules = schedule_value_dag_alternatives(operations, starts, value_limit)
        else:
            schedules = schedule_value_dag_frontier_alternatives(
                operations, frontier_registers, value_limit
            )
        if not schedules:
            raise ValueError("no valid register schedule")
    except (ValueError, RuntimeError):
        peak = 10**9
    return (
        not complete,
        -len(covered),
        len(operations),
        peak,
        tuple((op.result, op.operator, op.left, op.right) for op in operations),
    )


def plan_depth_layered_continuation(
    live_values: Iterable[int],
    missing_targets: Iterable[int],
    value_limit: int,
    *,
    max_intermediate_depth: int = 4,
    max_intermediate_nodes: int = 8,
    max_recipes_per_state: int = 128,
    max_states: int = 4096,
    max_candidates: int = 64,
    frontier_registers: Iterable[int | None] | None = None,
) -> SharedIntermediatePlan:
    """Search shared continuation DAGs with a true intermediate-depth bound.

    Frontier values have dependency depth zero. Each newly synthesized
    non-target value receives depth 1 + max(depth(left), depth(right)).
    Target-producing operations are terminal leaves and do not consume the
    intermediate-depth budget. Multiple intermediate nodes at the same depth
    are allowed and may be shared by several targets.

    The result is a bounded heuristic proposal, not an optimality claim.
    """
    starts = tuple(sorted(set(live_values)))
    goals = tuple(sorted(set(missing_targets)))
    if type(value_limit) is not int or value_limit <= 0:
        raise ValueError("value_limit must be a positive integer")
    if not starts:
        raise ValueError("live_values must contain at least one value")
    if any(
        type(v) is not int or v <= 0 or v > value_limit
        for v in starts + goals
    ):
        raise ValueError("frontier values and targets must be positive and within value_limit")
    if any(type(v) is not int or v < 0 for v in (max_intermediate_depth,)):
        raise ValueError("max_intermediate_depth must be a nonnegative integer")
    for name, value in (
        ("max_intermediate_nodes", max_intermediate_nodes),
        ("max_recipes_per_state", max_recipes_per_state),
        ("max_states", max_states),
        ("max_candidates", max_candidates),
    ):
        if type(value) is not int or value < 1:
            raise ValueError(f"{name} must be an integer >= 1")

    physical_frontier = None
    if frontier_registers is not None:
        physical_frontier = tuple(frontier_registers)
        if len(physical_frontier) != 48:
            raise ValueError("frontier_registers must contain exactly 48 slots")
        physical_live = frozenset(v for v in physical_frontier if v is not None)
        if physical_live != frozenset(starts):
            raise ValueError("frontier_registers live values must match live_values")
        if any(
            v is not None and (type(v) is not int or v <= 0 or v > value_limit)
            for v in physical_frontier
        ):
            raise ValueError("frontier_registers contains an invalid value")

    initial = _ContinuationState(
        available=frozenset(starts),
        operations=(),
        value_depth=tuple((value, 0) for value in starts),
        intermediate_count=0,
    )
    stack = [initial]
    visited = set()
    candidates = []
    expanded = 0
    goal_set = frozenset(goals)

    while stack and expanded < max_states:
        state = stack.pop()
        depths = state.depths()
        signature = tuple(
            (op.result, op.operator, op.left, op.right) for op in state.operations
        )
        key = (tuple(sorted(state.available)), signature)
        if key in visited:
            continue
        visited.add(key)
        expanded += 1

        recipes = _cached_pair_recipes(tuple(sorted(state.available)), value_limit)
        target_by_value = {}
        for recipe in recipes:
            if recipe.result in goal_set:
                target_by_value.setdefault(recipe.result, recipe)
        covered = frozenset(target_by_value)
        if covered:
            leaves = tuple(
                PlannedOperation(
                    target_by_value[target].left,
                    target_by_value[target].operator,
                    target_by_value[target].right,
                    target,
                    True,
                )
                for target in sorted(covered)
            )
            candidates.append((state.operations + leaves, covered))

        if (state.intermediate_count >= max_intermediate_nodes
                or max_intermediate_depth == 0):
            continue

        next_nodes = []
        for recipe in recipes:
            if recipe.result in state.available or recipe.result in goal_set:
                continue
            depth = 1 + max(depths[recipe.left], depths[recipe.right])
            if depth > max_intermediate_depth:
                continue
            operation = PlannedOperation(
                recipe.left, recipe.operator, recipe.right, recipe.result, False
            )
            next_nodes.append((
                _recipe_key(recipe),
                _ContinuationState(
                    available=state.available.union((recipe.result,)),
                    operations=state.operations + (operation,),
                    value_depth=tuple(sorted((*state.value_depth, (recipe.result, depth)))),
                    intermediate_count=state.intermediate_count + 1,
                ),
            ))
        next_nodes.sort(key=lambda item: item[0])
        for _key, child in reversed(next_nodes[:max_recipes_per_state]):
            stack.append(child)

    if not candidates:
        return SharedIntermediatePlan(
            operations=(),
            covered_targets=frozenset(),
            missing_targets=goals,
            initial_values=frozenset(starts),
        )

    ranked = sorted(
        candidates,
        key=lambda item: _proposal_rank(
            item[0], item[1], starts, value_limit, item[1] == goal_set,
            physical_frontier,
        ),
    )[:max_candidates]
    operations, covered = ranked[0]
    return SharedIntermediatePlan(
        operations=operations,
        covered_targets=covered,
        missing_targets=tuple(sorted(goal_set.difference(covered))),
        initial_values=frozenset(starts),
    )


def _recipe_key(recipe: object) -> tuple:
    return (
        recipe.result,
        recipe.operator,
        recipe.left,
        recipe.right,
    )
