"""Tests for true intermediate dependency-depth continuation search."""
from __future__ import annotations

import unittest

from elfcalc.continuation_search import plan_depth_layered_continuation
from elfcalc.register_schedule import schedule_value_dag_alternatives


class ContinuationSearchTests(unittest.TestCase):
    def test_target_leaf_does_not_consume_intermediate_depth(self):
        plan = plan_depth_layered_continuation(
            (2, 3), (5,), 100, max_intermediate_depth=0
        )
        self.assertEqual(plan.covered_targets, frozenset((5,)))
        self.assertEqual(plan.missing_targets, ())
        self.assertEqual(len(plan.operations), 1)
        self.assertTrue(plan.operations[0].is_target)

    def test_one_intermediate_layer_can_unlock_target_leaf(self):
        plan = plan_depth_layered_continuation(
            (2, 3), (10,), 100,
            max_intermediate_depth=1,
            max_intermediate_nodes=2,
            max_recipes_per_state=128,
            max_states=512,
        )
        self.assertEqual(plan.covered_targets, frozenset((10,)))
        self.assertEqual(plan.missing_targets, ())
        self.assertEqual(len(plan.operations), 2)
        self.assertFalse(plan.operations[0].is_target)
        self.assertTrue(plan.operations[1].is_target)

    def test_candidate_can_be_lowered_under_multiple_schedule_policies(self):
        plan = plan_depth_layered_continuation(
            (2, 3), (10,), 100,
            max_intermediate_depth=1,
            max_intermediate_nodes=2,
            max_states=512,
        )
        schedules = schedule_value_dag_alternatives(
            plan.operations, (2, 3), 100
        )
        self.assertTrue(schedules)
        self.assertTrue(all(len(program) == len(plan.operations)
                            for _name, program in schedules))

    def test_zero_intermediate_depth_does_not_invent_unreachable_target(self):
        plan = plan_depth_layered_continuation(
            (2, 3), (10,), 100, max_intermediate_depth=0
        )
        self.assertEqual(plan.covered_targets, frozenset())
        self.assertEqual(plan.missing_targets, (10,))


    def test_planner_accepts_exact_sparse_frontier(self):
        frontier = (2, 3) + (None,) * 46
        plan = plan_depth_layered_continuation(
            (2, 3), (10,), 100,
            max_intermediate_depth=1,
            max_intermediate_nodes=2,
            max_states=512,
            frontier_registers=frontier,
        )
        self.assertEqual(plan.covered_targets, frozenset((10,)))
        from elfcalc.register_schedule import schedule_value_dag_frontier_alternatives
        schedules = schedule_value_dag_frontier_alternatives(
            plan.operations, frontier, 100
        )
        self.assertTrue(schedules)
        self.assertTrue(all(
            all(0 <= instruction.destination < 48 for instruction in program)
            for _name, program in schedules
        ))


if __name__ == "__main__":
    unittest.main()
