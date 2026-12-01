import unittest

from elfcalc.dependency_cone import replay_prefix
from elfcalc.machine import Instruction
from elfcalc.puzzle import Puzzle


class PrefixFrontierTests(unittest.TestCase):
    def test_boundary_is_inclusive_and_returns_post_instruction_state(self):
        puzzle = Puzzle("inclusive", (2, 3), (5,), 100)
        program = (Instruction(0, 0, "+", 1),)
        frontier = replay_prefix(puzzle, program, 1)
        self.assertEqual(frontier.registers[0], 5)
        self.assertEqual(frontier.through_instruction, 1)
        self.assertEqual(frontier.trace[0].result_value, 5)

    def test_captures_operands_before_in_place_destination_write(self):
        puzzle = Puzzle("alias", (2, 3), (4,), 100)
        # R0 = R0 + R1; the trace must retain old R0=2, not new R0=5.
        program = (Instruction(0, 0, "+", 1),)
        frontier = replay_prefix(puzzle, program, 1)
        step = frontier.trace[0]
        self.assertEqual(step.left_value, 2)
        self.assertEqual(step.right_value, 3)
        self.assertEqual(step.previous_destination_value, 2)
        self.assertEqual(step.result_value, 5)

    def test_live_values_are_not_historical_values(self):
        puzzle = Puzzle("live", (2, 3), (5,), 100)
        program = (Instruction(0, 0, "+", 1),)
        frontier = replay_prefix(puzzle, program, 1)
        self.assertIn(2, frontier.seen_values)
        self.assertNotIn(2, frontier.live_values)
        self.assertIn(5, frontier.live_values)

    def test_zero_boundary_returns_initial_frontier(self):
        puzzle = Puzzle("zero", (7, 11), (18,), 100)
        frontier = replay_prefix(puzzle, (), 0)
        self.assertEqual(frontier.registers[:2], (7, 11))
        self.assertEqual(frontier.trace, ())

    def test_rejects_negative_register_before_python_negative_indexing(self):
        puzzle = Puzzle("bad-register", (2, 3), (5,), 100)
        program = (Instruction(-1, 0, "+", 1),)
        with self.assertRaisesRegex(ValueError, "invalid register reference"):
            replay_prefix(puzzle, program, 1)

    def test_rejects_boundary_beyond_program(self):
        puzzle = Puzzle("bounds", (2, 3), (5,), 100)
        with self.assertRaisesRegex(ValueError, "exceeds"):
            replay_prefix(puzzle, (), 1)


if __name__ == "__main__":
    unittest.main()
