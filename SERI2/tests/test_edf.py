"""Unit and command-line tests for the preemptive EDF assignment."""

import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Exercise2_EDF import schedule  # noqa: E402


SERI2_DIR = Path(__file__).resolve().parents[1]


def render(intervals, late_tasks):
    """Format a schedule using the assignment's output format."""
    lines = [str(len(intervals))]
    lines.extend(f"{start} {end} {task}" for start, end, task in intervals)
    lines.append(" ".join(map(str, [len(late_tasks), *late_tasks])))
    return "\n".join(lines) + "\n"


class EDFSchedulingTests(unittest.TestCase):
    def assert_schedule(self, tasks, intervals, late_tasks):
        actual_intervals, completion_times = schedule(tasks)
        self.assertEqual(actual_intervals, intervals)
        actual_late = [
            number
            for number, ((_, deadline, _), completion) in enumerate(
                zip(tasks, completion_times), 1
            )
            if completion > deadline
        ]
        self.assertEqual(actual_late, late_tasks)

    def test_official_sample_exact_cli_output(self):
        expected = (SERI2_DIR / "expected_output.txt").read_text(encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SERI2_DIR / "Exercise2_EDF.py")],
            input=(SERI2_DIR / "sample_input.txt").read_text(encoding="utf-8"),
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(result.stdout, expected)
        self.assertEqual(result.stderr, "")

    def test_a_single_task_finishes_exactly_at_its_deadline(self):
        self.assert_schedule(
            [(2, 5, 3)],
            [(0, 2, 0), (2, 5, 1)],
            [],
        )

    def test_b_preemption_and_equal_deadline_tie_breaking(self):
        self.assert_schedule(
            [(0, 10, 5), (2, 5, 1), (2, 5, 1)],
            [(0, 2, 1), (2, 3, 2), (3, 4, 3), (4, 7, 1)],
            [],
        )

    def test_c_unfinished_task_runs_to_completion_after_deadline(self):
        self.assert_schedule([(0, 2, 4)], [(0, 4, 1)], [1])

    def test_d_multiple_idle_intervals_are_merged(self):
        self.assert_schedule(
            [(2, 5, 1), (7, 10, 1)],
            [(0, 2, 0), (2, 3, 1), (3, 7, 0), (7, 8, 2)],
            [],
        )

    def test_simultaneously_released_jobs_use_deadline_then_number(self):
        self.assert_schedule(
            [(0, 8, 1), (0, 4, 1), (0, 4, 1)],
            [(0, 1, 2), (1, 2, 3), (2, 3, 1)],
            [],
        )

    def test_different_release_times_and_preemption_at_release_boundary(self):
        self.assert_schedule(
            [(0, 20, 7), (2, 5, 1), (4, 7, 1)],
            [(0, 2, 1), (2, 3, 2), (3, 4, 1), (4, 5, 3), (5, 9, 1)],
            [],
        )

    def test_several_late_tasks_are_listed_in_task_number_order(self):
        self.assert_schedule(
            [(0, 1, 2), (0, 2, 2), (0, 3, 2)],
            [(0, 2, 1), (2, 4, 2), (4, 6, 3)],
            [1, 2, 3],
        )

    def test_late_list_uses_original_order_not_deadline_order(self):
        self.assert_schedule(
            [(0, 3, 4), (0, 5, 1), (4, 5, 2)],
            [(0, 4, 1), (4, 5, 2), (5, 7, 3)],
            [1, 3],
        )

    def test_completion_after_deadline_is_late_but_exact_completion_is_not(self):
        self.assert_schedule(
            [(0, 1, 2), (0, 5, 2)],
            [(0, 2, 1), (2, 4, 2)],
            [1],
        )

    def test_idle_from_time_zero_is_merged(self):
        self.assert_schedule([(3, 6, 1)], [(0, 3, 0), (3, 4, 1)], [])

    def test_maximum_task_count_and_execution_time(self):
        tasks = [(0, 10_000, 100)] * 100
        intervals, completion_times = schedule(tasks)
        self.assertEqual(len(intervals), 100)
        self.assertEqual(intervals[0], (0, 100, 1))
        self.assertEqual(intervals[-1], (9_900, 10_000, 100))
        self.assertEqual(completion_times, list(range(100, 10_001, 100)))

    def test_maximum_deadline_and_nonzero_release(self):
        self.assert_schedule([(9_999, 10_000, 1)], [(0, 9_999, 0), (9_999, 10_000, 1)], [])

    def test_formatting_of_no_late_tasks_has_only_zero_on_final_line(self):
        intervals, _ = schedule([(0, 1, 1)])
        self.assertEqual(render(intervals, []), "1\n0 1 1\n0\n")


if __name__ == "__main__":
    unittest.main()
