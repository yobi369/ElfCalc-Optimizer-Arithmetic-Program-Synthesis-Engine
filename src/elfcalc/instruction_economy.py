"""Instruction-economy decomposition for exact, replay-valid puzzle programs.

The decomposition separates first-time required target outputs, useful
non-target intermediates, dead non-target intermediates, and duplicate
results. It tracks register-version dependencies so overwritten registers do
not corrupt the dependency analysis.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Sequence

from .machine import ArithmeticMachine, Instruction, MachineError
from .puzzle import Puzzle
from .validation import validate_program


@dataclass(frozen=True, slots=True)
class InstructionEconomy:
    puzzle_id: str
    instruction_count: int
    valid: bool
    complete: bool
    target_producing_instructions: int
    useful_non_target_intermediates: int
    dead_non_target_intermediates: int
    duplicate_results: int
    mandatory_target_outputs: int
    above_lower_bound: int
    instructions_per_missing_target: float
    error: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def decompose_instruction_economy(
    puzzle: Puzzle, program: Sequence[Instruction]
) -> InstructionEconomy:
    """Classify every instruction after exact validation and dependency tracing.

    An intermediate is useful only if its specific register-version result is
    an ancestor of a first-time required-target output. Duplicate results are
    counted separately, even if they repeat a target or a useful value.
    """
    instructions = tuple(program)
    replay = validate_program(puzzle, instructions)
    if not replay.valid:
        return InstructionEconomy(
            puzzle_id=puzzle.puzzle_id,
            instruction_count=len(instructions),
            valid=False,
            complete=False,
            target_producing_instructions=0,
            useful_non_target_intermediates=0,
            dead_non_target_intermediates=0,
            duplicate_results=0,
            mandatory_target_outputs=len(puzzle.missing_targets),
            above_lower_bound=0,
            instructions_per_missing_target=0.0,
            error=replay.error,
        )

    machine = ArithmeticMachine(
        puzzle.starting_values,
        value_limit=puzzle.value_limit,
        require_positive=True,
    )
    producer_by_register: list[int | None] = list(range(len(puzzle.starting_values)))
    producer_by_register.extend([None] * (48 - len(producer_by_register)))
    dependencies: list[tuple[int, ...]] = []
    first_target_producers: set[int] = set()
    seen_targets = set(puzzle.initially_covered)
    duplicate_results = 0
    target_set = set(puzzle.targets)

    try:
        for index, instruction in enumerate(instructions):
            left_producer = producer_by_register[instruction.left]
            right_producer = producer_by_register[instruction.right]
            dependencies.append(tuple(
                producer for producer in (left_producer, right_producer)
                if producer is not None and producer >= len(puzzle.starting_values)
            ))
            existed_before = machine.registers and (
                machine.registers[instruction.left] is not None
            )
            # Check the result against all values seen before this instruction.
            lhs = machine.registers[instruction.left]
            rhs = machine.registers[instruction.right]
            if lhs is None or rhs is None:
                raise MachineError("instruction reads an uninitialized register")
            if instruction.operator == "+":
                expected = lhs + rhs
            elif instruction.operator == "-":
                expected = lhs - rhs
            elif instruction.operator == "*":
                expected = lhs * rhs
            elif instruction.operator == "/":
                if rhs == 0 or lhs % rhs:
                    raise MachineError("division must be exact and nonzero")
                expected = lhs // rhs
            else:
                raise MachineError(f"unsupported operator: {instruction.operator!r}")

            duplicate = expected in machine.seen_values
            machine.execute(instruction)
            if duplicate:
                duplicate_results += 1
            elif expected in target_set and expected not in seen_targets:
                first_target_producers.add(index)
                seen_targets.add(expected)
            producer_by_register[instruction.destination] = index
    except (MachineError, IndexError, TypeError, AttributeError) as exc:
        return InstructionEconomy(
            puzzle_id=puzzle.puzzle_id,
            instruction_count=len(instructions),
            valid=False,
            complete=False,
            target_producing_instructions=0,
            useful_non_target_intermediates=0,
            dead_non_target_intermediates=0,
            duplicate_results=duplicate_results,
            mandatory_target_outputs=len(puzzle.missing_targets),
            above_lower_bound=0,
            instructions_per_missing_target=0.0,
            error=str(exc),
        )

    useful_ancestors: set[int] = set()
    pending = list(first_target_producers)
    while pending:
        current = pending.pop()
        if current in useful_ancestors:
            continue
        useful_ancestors.add(current)
        pending.extend(dependencies[current])

    useful_intermediates = 0
    dead_intermediates = 0
    for index in range(len(instructions)):
        if index in first_target_producers:
            continue
        # Every non-duplicate, non-target result is an intermediate.
        # A target already present in the seed set is necessarily a duplicate.
        # Other target values are first-time outputs and are counted above.
        # Duplicate instructions are excluded from intermediate counts.
        # Reconstructing the result list is unnecessary: the duplicate count
        # and target producer set partition the instruction stream; use the
        # captured target-producing indices and replayed values below.
        pass

    # Re-run only to classify non-duplicate, non-target instructions while
    # preserving the same register-version semantics.
    machine = ArithmeticMachine(
        puzzle.starting_values,
        value_limit=puzzle.value_limit,
        require_positive=True,
    )
    for index, instruction in enumerate(instructions):
        lhs = machine.registers[instruction.left]
        rhs = machine.registers[instruction.right]
        assert lhs is not None and rhs is not None
        if instruction.operator == "+":
            result = lhs + rhs
        elif instruction.operator == "-":
            result = lhs - rhs
        elif instruction.operator == "*":
            result = lhs * rhs
        else:
            result = lhs // rhs
        duplicate = result in machine.seen_values
        machine.execute(instruction)
        if not duplicate and result not in target_set:
            if index in useful_ancestors:
                useful_intermediates += 1
            else:
                dead_intermediates += 1

    missing_count = len(puzzle.missing_targets)
    count = len(instructions)
    return InstructionEconomy(
        puzzle_id=puzzle.puzzle_id,
        instruction_count=count,
        valid=True,
        complete=replay.complete,
        target_producing_instructions=len(first_target_producers),
        useful_non_target_intermediates=useful_intermediates,
        dead_non_target_intermediates=dead_intermediates,
        duplicate_results=duplicate_results,
        mandatory_target_outputs=missing_count,
        above_lower_bound=count - missing_count,
        instructions_per_missing_target=(count / missing_count if missing_count else 0.0),
        error=None if replay.complete else (
            f"program is incomplete; missing targets={list(replay.missing_targets)}"
        ),
    )
