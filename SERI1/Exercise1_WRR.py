"""Simulate weighted round-robin CPU scheduling for the Series 1 assignment."""

from collections import deque
import sys


def schedule(tasks):
    """Return execution turns and completion times for ``(execution, weight)`` pairs."""
    remaining = [execution for execution, _ in tasks]
    ready = deque(range(len(tasks)))
    turns = []
    completion_times = [0] * len(tasks)
    current_time = 0

    while ready:
        task_index = ready.popleft()
        weight = tasks[task_index][1]
        run_time = min(remaining[task_index], weight)
        start_time = current_time
        current_time += run_time
        remaining[task_index] -= run_time
        turns.append((start_time, current_time, task_index + 1))

        if remaining[task_index] > 0:
            ready.append(task_index)
        else:
            completion_times[task_index] = current_time

    return turns, completion_times


def main():
    values = list(map(int, sys.stdin.buffer.read().split()))
    if not values:
        raise SystemExit("Expected a task count and task data on standard input.")

    task_count = values[0]
    if not 1 <= task_count <= 100 or len(values) != 1 + 2 * task_count:
        raise SystemExit("Input must contain n followed by exactly n execution/weight pairs.")

    tasks = list(zip(values[1::2], values[2::2]))
    if any(not 1 <= value <= 100 for task in tasks for value in task):
        raise SystemExit("Execution times and weights must be between 1 and 100.")

    turns, completion_times = schedule(tasks)
    output = [str(len(turns))]
    output.extend(f"{start} {end} {task}" for start, end, task in turns)
    output.append(" ".join(map(str, completion_times)))
    sys.stdout.write("\n".join(output) + "\n")


if __name__ == "__main__":
    main()
