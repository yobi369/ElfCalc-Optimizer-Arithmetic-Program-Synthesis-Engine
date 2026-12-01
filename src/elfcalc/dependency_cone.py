"""Auditable prefix replay and register-version tracing for dependency searches.

This module records pre-write operands so in-place destination aliases cannot
corrupt dependency reconstruction. It is a tracing primitive, not a solver.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .machine import ArithmeticMachine, Instruction, MachineError, REGISTER_COUNT
from .puzzle import Puzzle


@dataclass(frozen=True, slots=True)
class InstructionTrace:
    """One instruction with its register values captured before the write."""

    index: int
    instruction: Instruction
    left_value: int
    right_value: int
    previous_destination_value: int | None
    result_value: int


@dataclass(frozen=True, slots=True)
class PrefixFrontier:
    """Exact VM state immediately after an inclusive instruction boundary."""

    through_instruction: int
    registers: tuple[int | None, ...]
    seen_values: frozenset[int]
    trace: tuple[InstructionTrace, ...]

    @property
    def live_values(self) -> frozenset[int]:
        """Values currently resident in registers (not historical seen values)."""
        return frozenset(value for value in self.registers if value is not None)


def replay_prefix(
    puzzle: Puzzle,
    program: Sequence[Instruction],
    through_instruction: int,
) -> PrefixFrontier:
    """Replay exactly the first N instructions and return the post-N frontier.

    The boundary is one-based and inclusive; zero is also accepted to request
    the untouched initial state. Operands and the old destination are captured
    before execution, preserving semantics when destination aliases a source.
    """
    if type(through_instruction) is not int or through_instruction < 0:
        raise ValueError("through_instruction must be a nonnegative integer")
    if through_instruction > len(program):
        raise ValueError("prefix boundary exceeds program length")

    machine = ArithmeticMachine(
        puzzle.starting_values,
        value_limit=puzzle.value_limit,
        require_positive=True,
    )
    trace: list[InstructionTrace] = []
    for offset, instruction in enumerate(program[:through_instruction], start=1):
        indexes = (
            getattr(instruction, "left", None),
            getattr(instruction, "right", None),
            getattr(instruction, "destination", None),
        )
        if any(type(index) is not int or not 0 <= index < REGISTER_COUNT for index in indexes):
            raise ValueError(f"invalid register reference at instruction {offset}")
        left_index, right_index, destination_index = indexes
        left = machine.registers[left_index]
        right = machine.registers[right_index]
        old_destination = machine.registers[destination_index]
        if left is None or right is None:
            raise ValueError(f"uninitialized source at instruction {offset}")
        try:
            result = machine.execute(instruction)
        except MachineError as exc:
            raise ValueError(f"prefix replay failed at instruction {offset}: {exc}") from exc
        trace.append(InstructionTrace(
            index=offset,
            instruction=instruction,
            left_value=left,
            right_value=right,
            previous_destination_value=old_destination,
            result_value=result,
        ))

    return PrefixFrontier(
        through_instruction=through_instruction,
        registers=tuple(machine.registers),
        seen_values=frozenset(machine.seen_values),
        trace=tuple(trace),
    )
