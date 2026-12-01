"""Register allocation for abstract shared-intermediate arithmetic plans.

The scheduler supports compact value-only planning and exact sparse-register
continuation from a captured 48-register VM frontier. Every emitted suffix is
independently replayed with the same physical register layout.
"""
from __future__ import annotations

from collections import Counter
from typing import Sequence

from .machine import ArithmeticMachine, Instruction, MachineError, REGISTER_COUNT


def _reorder_for_liveness(
    operations: Sequence[object],
    starting_values: Sequence[int],
    ordering: str = "balanced",
) -> tuple[object, ...]:
    """Topologically reorder ready DAG nodes using a deterministic policy."""
    policies = {"balanced", "free_registers", "target_first", "reverse_stable"}
    if ordering not in policies:
        raise ValueError(f"unknown scheduling order: {ordering!r}")
    pending = list(enumerate(operations))
    remaining = Counter()
    for operation in operations:
        remaining[operation.left] += 1
        remaining[operation.right] += 1
    available = set(starting_values)
    ordered = []
    while pending:
        ready = [
            (index, op) for index, op in pending
            if op.left in available and op.right in available
        ]
        if not ready:
            raise ValueError("DAG contains a cycle, duplicate result, or missing dependency")
        ranked = []
        for index, op in ready:
            if op.result in available:
                raise ValueError("DAG result duplicates an already available value")
            uses = Counter((op.left, op.right))
            freed = sum(
                1 for value, count in uses.items() if remaining[value] == count
            )
            live_after = sum(
                1 for value in available if remaining[value] - uses[value] > 0
            )
            if remaining[op.result] > 0:
                live_after += 1
            is_target = bool(getattr(op, "is_target", False))
            if ordering == "free_registers":
                rank = (-freed, live_after, not is_target, op.result, index)
            elif ordering == "target_first":
                rank = (not is_target, live_after, -freed, op.result, index)
            elif ordering == "reverse_stable":
                rank = (live_after, -freed, not is_target, -op.result, -index)
            else:
                rank = (live_after, -freed, not is_target, op.result, index)
            ranked.append((rank, index, op))
        _, chosen_index, chosen = min(ranked, key=lambda item: item[0])
        ordered.append(chosen)
        remaining[chosen.left] -= 1
        remaining[chosen.right] -= 1
        available.add(chosen.result)
        pending = [(index, op) for index, op in pending if index != chosen_index]
    return tuple(ordered)


def estimate_peak_live_values(
    operations: Sequence[object],
    starting_values: Sequence[int],
    ordering: str = "balanced",
) -> int:
    """Estimate peak simultaneously-live value count for a chosen ordering."""
    ordered = _reorder_for_liveness(operations, starting_values, ordering)
    remaining = Counter()
    for operation in ordered:
        remaining[operation.left] += 1
        remaining[operation.right] += 1
    available = set(starting_values)
    peak = sum(1 for value in available if remaining[value] > 0)
    for operation in ordered:
        remaining[operation.left] -= 1
        remaining[operation.right] -= 1
        available.add(operation.result)
        peak = max(
            peak,
            sum(1 for value in available if remaining[value] > 0),
        )
    return peak


def _allocate_and_replay(
    operations: Sequence[object],
    initial_registers: Sequence[int | None],
    value_limit: int,
    ordering: str,
) -> tuple[Instruction, ...]:
    if len(initial_registers) != REGISTER_COUNT:
        raise ValueError(f"initial_registers must contain exactly {REGISTER_COUNT} slots")
    if any(
        value is not None and (type(value) is not int or value <= 0 or value > value_limit)
        for value in initial_registers
    ):
        raise ValueError("frontier registers must be positive integers or None")
    starts = tuple(value for value in initial_registers if value is not None)
    if not starts:
        raise ValueError("frontier must contain at least one live register")
    ordered = _reorder_for_liveness(operations, starts, ordering)

    remaining = Counter()
    for operation in ordered:
        remaining[operation.left] += 1
        remaining[operation.right] += 1

    registers = list(initial_registers)
    locations: dict[int, set[int]] = {}
    for index, value in enumerate(registers):
        if value is not None:
            locations.setdefault(value, set()).add(index)

    program: list[Instruction] = []
    for operation in ordered:
        values = (operation.left, operation.right, operation.result)
        if any(type(value) is not int for value in values):
            raise ValueError("DAG operands and results must be integers")
        if operation.operator not in {"+", "-", "*", "/"}:
            raise ValueError(f"unsupported DAG operator: {operation.operator!r}")
        if operation.operator == "+":
            expected = operation.left + operation.right
        elif operation.operator == "-":
            expected = operation.left - operation.right
        elif operation.operator == "*":
            expected = operation.left * operation.right
        else:
            if operation.right == 0 or operation.left % operation.right:
                raise ValueError("DAG division must be exact with a nonzero divisor")
            expected = operation.left // operation.right
        if operation.result != expected:
            raise ValueError(
                f"DAG operation result mismatch: declared {operation.result}, "
                f"computed {expected}"
            )
        if expected <= 0 or expected > value_limit:
            raise ValueError("DAG operation result is outside value_limit")

        left_slots = locations.get(operation.left)
        right_slots = locations.get(operation.right)
        if not left_slots or not right_slots:
            raise ValueError(f"DAG is not schedulable: missing operand for {operation!r}")
        left_register = min(left_slots)
        right_register = min(right_slots)

        remaining[operation.left] -= 1
        remaining[operation.right] -= 1
        free = [index for index, value in enumerate(registers) if value is None]
        if free:
            destination = min(free)
        else:
            reusable = [
                index for index, value in enumerate(registers)
                if value is not None and remaining[value] <= 0
            ]
            if not reusable:
                raise ValueError("DAG exceeds available registers under current ordering")
            destination = min(reusable)

        previous = registers[destination]
        if previous is not None:
            locations[previous].remove(destination)
            if not locations[previous]:
                del locations[previous]
        registers[destination] = operation.result
        locations.setdefault(operation.result, set()).add(destination)
        program.append(Instruction(
            destination=destination,
            left=left_register,
            operator=operation.operator,
            right=right_register,
        ))

    # The VM constructor accepts compact initial values; restore the exact
    # sparse register snapshot before replaying the suffix.
    machine = ArithmeticMachine(starts, value_limit=value_limit, require_positive=True)
    machine.registers = list(initial_registers)
    try:
        machine.run(program)
    except MachineError as exc:
        raise ValueError(f"scheduled continuation failed sparse-frontier replay: {exc}") from exc
    for operation in ordered:
        if operation.result not in machine.seen_values:
            raise ValueError("scheduled continuation did not produce every DAG value")
    return tuple(program)


def schedule_value_dag(
    operations: Sequence[object],
    starting_values: Sequence[int],
    value_limit: int,
    *,
    ordering: str = "balanced",
) -> tuple[Instruction, ...]:
    """Schedule a value DAG from a compact bank of initial values."""
    if not starting_values or len(starting_values) > REGISTER_COUNT:
        raise ValueError("starting_values must fit the machine register bank")
    if type(value_limit) is not int or value_limit <= 0:
        raise ValueError("value_limit must be a positive integer")
    registers = tuple(starting_values) + (None,) * (REGISTER_COUNT - len(starting_values))
    return _allocate_and_replay(operations, registers, value_limit, ordering)


def schedule_value_dag_from_frontier(
    operations: Sequence[object],
    frontier_registers: Sequence[int | None],
    value_limit: int,
    *,
    ordering: str = "balanced",
) -> tuple[Instruction, ...]:
    """Schedule a suffix without compacting or renumbering the original registers.

    The input must be the exact 48-slot register tuple immediately after the
    preserved prefix. Returned instructions are safe to append to that prefix.
    """
    if type(value_limit) is not int or value_limit <= 0:
        raise ValueError("value_limit must be a positive integer")
    return _allocate_and_replay(operations, frontier_registers, value_limit, ordering)


def schedule_value_dag_alternatives(
    operations: Sequence[object],
    starting_values: Sequence[int],
    value_limit: int,
) -> tuple[tuple[str, tuple[Instruction, ...]], ...]:
    """Return distinct compact-bank schedules independently replayed by the VM."""
    return _schedule_alternatives(
        operations,
        tuple(starting_values) + (None,) * (REGISTER_COUNT - len(starting_values)),
        value_limit,
    )


def schedule_value_dag_frontier_alternatives(
    operations: Sequence[object],
    frontier_registers: Sequence[int | None],
    value_limit: int,
) -> tuple[tuple[str, tuple[Instruction, ...]], ...]:
    """Return distinct suffix schedules preserving an exact sparse frontier."""
    return _schedule_alternatives(operations, tuple(frontier_registers), value_limit)


def _schedule_alternatives(
    operations: Sequence[object],
    registers: Sequence[int | None],
    value_limit: int,
) -> tuple[tuple[str, tuple[Instruction, ...]], ...]:
    alternatives = []
    seen = set()
    for ordering in ("balanced", "free_registers", "target_first", "reverse_stable"):
        try:
            program = _allocate_and_replay(operations, registers, value_limit, ordering)
        except (ValueError, RuntimeError):
            continue
        signature = tuple(
            (instruction.destination, instruction.left,
             instruction.operator, instruction.right)
            for instruction in program
        )
        if signature not in seen:
            seen.add(signature)
            alternatives.append((ordering, program))
    return tuple(alternatives)
