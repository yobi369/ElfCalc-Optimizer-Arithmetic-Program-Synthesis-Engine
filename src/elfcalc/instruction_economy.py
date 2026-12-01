"""Instruction-economy decomposition for exact, replay-valid puzzle programs.

The analysis separates first-time required target outputs, useful non-target
intermediates, dead non-target intermediates, and duplicate results. It tracks
register-version dependencies so overwrites are handled correctly.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Sequence

from .machine import REGISTER_COUNT, ArithmeticMachine, Instruction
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
    """Classify instructions by first-time target contribution and dependencies.

    A non-target intermediate is useful only when that exact register-version
    result is an ancestor of a first-time required-target output. Duplicate
    results are counted separately, including repeated targets.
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
    producer_by_register: list[int | None] = (
        [None] * len(puzzle.starting_values)
        + [None] * (REGISTER_COUNT - len(puzzle.starting_values))
    )
    dependencies: list[tuple[int, ...]] = []
    result_values: list[int] = []
    duplicate_flags: list[bool] = []
    first_target_producers: set[int] = set()
    target_set = set(puzzle.targets)
    duplicate_results = 0

    for index, instruction in enumerate(instructions):
        dependencies.append(tuple(
            producer
            for producer in (
                producer_by_register[instruction.left],
                producer_by_register[instruction.right],
            )
            if producer is not None
        ))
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
        result_values.append(result)
        duplicate_flags.append(duplicate)
        if duplicate:
            duplicate_results += 1
        elif result in target_set:
            first_target_producers.add(index)
        producer_by_register[instruction.destination] = index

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
    for index, result in enumerate(result_values):
        if duplicate_flags[index] or index in first_target_producers or result in target_set:
            continue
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
