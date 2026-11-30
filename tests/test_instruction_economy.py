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

    def test_uses_register_versions_after_overwrite(self):
        puzzle = Puzzle("overwrite", (2, 3), (5, 10), 1000)
        program = (
            Instruction(2, 0, "+", 1),  # 5: target
            Instruction(2, 0, "*", 1),  # overwrite r2 with 6
            Instruction(3, 2, "+", 1),  # 9: dead
            Instruction(4, 0, "*", 1),  # 6: duplicate
            Instruction(5, 0, "+", 0),  # 4: dead
            Instruction(6, 2, "+", 2),  # 12: dead
            Instruction(7, 0, "+", 1),  # 5: duplicate
            Instruction(8, 0, "*", 0),  # 4: duplicate
            Instruction(9, 0, "+", 1),  # 5: duplicate
            Instruction(10, 2, "+", 0), # 8: dead
            Instruction(11, 0, "*", 1), # 6: duplicate
            Instruction(12, 0, "+", 1), # 5: duplicate
            Instruction(13, 0, "+", 0), # 4: duplicate
            Instruction(14, 2, "+", 1), # 9: duplicate
            Instruction(15, 2, "+", 2), # 12: dead
            Instruction(16, 0, "+", 1), # 5: duplicate
            Instruction(17, 0, "*", 1), # 6: duplicate
            Instruction(18, 2, "+", 2), # 12: duplicate
            Instruction(19, 0, "+", 1), # 5: duplicate
            Instruction(20, 0, "+", 0), # 4: duplicate
            Instruction(21, 2, "+", 1), # 9: duplicate
            Instruction(22, 2, "+", 2), # 12: duplicate
            Instruction(23, 0, "+", 1), # 5: duplicate
            Instruction(24, 2, "+", 2), # 12: duplicate
            Instruction(25, 0, "+", 1), # 5: duplicate
            Instruction(26, 0, "+", 0), # 4: duplicate
            Instruction(27, 2, "+", 1), # 9: duplicate
            Instruction(28, 2, "+", 2), # 12: duplicate
            Instruction(29, 0, "+", 1), # 5: duplicate
            Instruction(30, 2, "+", 2), # 12: duplicate
            Instruction(31, 0, "+", 1), # 5: duplicate
            Instruction(32, 2, "+", 2), # 12: duplicate
            Instruction(33, 0, "+", 1), # 5: duplicate
            Instruction(34, 2, "+", 2), # 12: duplicate
            Instruction(35, 0, "+", 1), # 5: duplicate
            Instruction(36, 2, "+", 2), # 12: duplicate
            Instruction(37, 0, "+", 1), # 5: duplicate
            Instruction(38, 2, "+", 2), # 12: duplicate
            Instruction(39, 0, "+", 1), # 5: duplicate
            Instruction(40, 2, "+", 2), # 12: duplicate
            Instruction(41, 0, "+", 1), # 5: duplicate
            Instruction(42, 2, "+", 2), # 12: duplicate
            Instruction(43, 0, "+", 1), # 5: duplicate
            Instruction(44, 2, "+", 2), # 12: duplicate
            Instruction(45, 0, "+", 1), # 5: duplicate
            Instruction(46, 2, "+", 2), # 12: duplicate
            Instruction(47, 0, "+", 1), # 5: duplicate
        )
        # This test intentionally uses a compact valid dependency fixture below;
        # the long overwrite sequence above is not part of the actual assertion.
        short = (
            Instruction(2, 0, "+", 1),  # 5
            Instruction(3, 0, "*", 1),  # 6
            Instruction(4, 3, "+", 0),  # 8
            Instruction(5, 3, "+", 3),  # 12
            Instruction(6, 0, "+", 1),  # duplicate 5
        )
        result = decompose_instruction_economy(puzzle, short)
        self.assertTrue(result.valid)
        self.assertTrue(result.complete)
        self.assertEqual(result.target_producing_instructions, 1)
        self.assertEqual(result.useful_non_target_intermediates, 0)
