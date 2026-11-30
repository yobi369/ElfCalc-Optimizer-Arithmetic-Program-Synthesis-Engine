"""Tests for instruction-economy classification and register provenance."""
from unittest import TestCase

from elfcalc.instruction_economy import decompose_instruction_economy
from elfcalc.machine import Instruction
from elfcalc.puzzle import Puzzle


class InstructionEconomyTests(TestCase):
    def test_separates_targets_useful_dead_and_duplicate_results(self):
        puzzle = Puzzle("economy", (2, 3), (12, 18), 1000)
        program = (
            Instruction(2, 0, "*", 1),  # 6: useful shared intermediate
            Instruction(3, 2, "+", 2),  # 12: required target
            Instruction(4, 2, "*", 1),  # 18: required target
            Instruction(5, 0, "+", 1),  # 5: dead intermediate
            Instruction(6, 0, "*", 1),  # 6: duplicate result
        )
        result = decompose_instruction_economy(puzzle, program)
        self.assertTrue(result.valid)
        self.assertTrue(result.complete)
        self.assertEqual(result.target_producing_instructions, 2)
        self.assertEqual(result.useful_non_target_intermediates, 1)
        self.assertEqual(result.dead_non_target_intermediates, 1)
        self.assertEqual(result.duplicate_results, 1)
        self.assertEqual(result.above_lower_bound, 3)

    def test_tracks_latest_register_version_after_overwrite(self):
        puzzle = Puzzle("overwrite", (2, 3), (5, 10), 1000)
        program = (
            Instruction(2, 0, "+", 1),  # 5: target, later overwritten
            Instruction(3, 0, "*", 1),  # 6: useful intermediate
            Instruction(2, 0, "+", 0),  # 4: useful intermediate, overwrites 5
            Instruction(4, 3, "+", 2),  # 10: target depends on 6 and 4
        )
        result = decompose_instruction_economy(puzzle, program)
        self.assertTrue(result.valid)
        self.assertTrue(result.complete)
        self.assertEqual(result.target_producing_instructions, 2)
        self.assertEqual(result.useful_non_target_intermediates, 2)
        self.assertEqual(result.dead_non_target_intermediates, 0)
        self.assertEqual(result.duplicate_results, 0)

    def test_rejects_invalid_program_instead_of_classifying_it(self):
        puzzle = Puzzle("invalid", (2, 3), (5,), 1000)
        result = decompose_instruction_economy(
            puzzle, (Instruction(2, 0, "/", 1),)
        )
        self.assertFalse(result.valid)
        self.assertFalse(result.complete)
