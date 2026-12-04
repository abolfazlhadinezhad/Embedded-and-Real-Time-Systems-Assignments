"""Standard-library tests for the weighted round-robin assignment solution."""

import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Exercise1_WRR import schedule  # noqa: E402


SERI1_DIR = Path(__file__).resolve().parents[1]


class WeightedRoundRobinTests(unittest.TestCase):
    def test_original_sample_and_command_line_output(self):
        sample = "3\n4 1\n4 2\n2 3\n"
        expected = (SERI1_DIR / "expected_output.txt").read_text(encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SERI1_DIR / "Exercise1_WRR.py")],
            input=sample,
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(result.stdout, expected)
        self.assertEqual(result.stderr, "")

    def test_single_task_keeps_weighted_turns(self):
        self.assertEqual(
            schedule([(5, 2)]),
            ([(0, 2, 1), (2, 4, 1), (4, 5, 1)], [5]),
        )

    def test_weight_greater_than_execution_time(self):
        self.assertEqual(
            schedule([(2, 5), (3, 5)]),
            ([(0, 2, 1), (2, 5, 2)], [2, 5]),
        )

    def test_weight_equal_to_execution_time(self):
        self.assertEqual(schedule([(4, 4)]), ([(0, 4, 1)], [4]))

    def test_identical_weights(self):
        self.assertEqual(
            schedule([(3, 2), (4, 2)]),
            ([(0, 2, 1), (2, 4, 2), (4, 5, 1), (5, 7, 2)], [5, 7]),
        )

    def test_different_weights(self):
        turns, completions = schedule([(5, 1), (4, 3), (2, 2)])
        self.assertEqual(
            turns,
            [(0, 1, 1), (1, 4, 2), (4, 6, 3), (6, 7, 1), (7, 8, 2), (8, 9, 1), (9, 10, 1), (10, 11, 1)],
        )
        self.assertEqual(completions, [11, 8, 6])

    def test_consecutive_turns_are_not_merged(self):
        turns, _ = schedule([(5, 2), (1, 1)])
        self.assertEqual(turns[-2:], [(3, 5, 1), (5, 6, 1)])

    def test_minimum_constraints(self):
        self.assertEqual(schedule([(1, 1)]), ([(0, 1, 1)], [1]))

    def test_maximum_constraints(self):
        turns, completions = schedule([(100, 1)] * 100)
        self.assertEqual(len(turns), 10_000)
        self.assertEqual(turns[0], (0, 1, 1))
        self.assertEqual(turns[-1], (9_999, 10_000, 100))
        self.assertEqual(completions, list(range(9_901, 10_001)))

    def test_completion_times_stay_in_original_task_order(self):
        turns, completions = schedule([(2, 1), (3, 3), (1, 1)])
        self.assertEqual(turns, [(0, 1, 1), (1, 4, 2), (4, 5, 3), (5, 6, 1)])
        self.assertEqual(completions, [6, 4, 5])


if __name__ == "__main__":
    unittest.main()
