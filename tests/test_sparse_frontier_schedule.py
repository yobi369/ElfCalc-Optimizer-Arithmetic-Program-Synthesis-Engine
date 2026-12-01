"""Regression tests for compact and sparse-frontier register scheduling."""
from __future__ import annotations

import unittest

from elfcalc.register_schedule import (
    schedule_value_dag_frontier_alternatives,
    schedule_value_dag_from_frontier,
)
from elfcalc.shared_intermediate import PlannedOperation


class SparseFrontierScheduleTests(unittest.TestCase):
    def test_suffix_uses_original_register_numbers_and_preserves_holes(self):
        frontier = [None] * 48
        frontier[4] = 2
        frontier[17] = 3
        operation = PlannedOperation(2, "+", 3, 5, True)

        suffix = schedule_value_dag_from_frontier(
            (operation,), frontier, 100
        )

        self.assertEqual(len(suffix), 1)
        self.assertEqual(suffix[0].left, 4)
        self.assertEqual(suffix[0].right, 17)
        self.assertEqual(frontier[4], 2)
        self.assertEqual(frontier[17], 3)

    def test_alternatives_are_replayed_from_the_exact_sparse_frontier(self):
        frontier = [None] * 48
        frontier[9] = 4
        frontier[31] = 6
        operations = (PlannedOperation(4, "*", 6, 24, True),)

        alternatives = schedule_value_dag_frontier_alternatives(
            operations, frontier, 100
        )

        self.assertTrue(alternatives)
        for _policy, suffix in alternatives:
            self.assertEqual(len(suffix), 1)
            self.assertEqual(suffix[0].left, 9)
            self.assertEqual(suffix[0].right, 31)

    def test_rejects_non_48_slot_frontier(self):
        with self.assertRaisesRegex(ValueError, "exactly 48"):
            schedule_value_dag_from_frontier(
                (PlannedOperation(2, "+", 3, 5, True),), (2, 3), 100
            )


if __name__ == "__main__":
    unittest.main()
