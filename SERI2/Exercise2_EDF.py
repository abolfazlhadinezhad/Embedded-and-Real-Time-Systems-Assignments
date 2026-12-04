"""Simulate preemptive EDF scheduling for independent jobs."""

import heapq
import sys


def schedule(tasks):
    """Return merged execution intervals and completion times.

    Each task is an ``(release_time, deadline, execution_time)`` tuple.
    Task numbers in the returned intervals are one-based; zero represents idle.
    """
    release_events = sorted(
        (release_time, task_number, deadline, execution_time)
        for task_number, (release_time, deadline, execution_time) in enumerate(tasks, 1)
    )
    remaining = [execution_time for _, _, execution_time in tasks]
    completion_times = [None] * len(tasks)
    ready = []
    intervals = []
    next_event = 0
    current_time = 0
    completed_tasks = 0

    def record_unit(task_number, end_time):
        """Extend the last interval when the task number remains unchanged."""
        if intervals and intervals[-1][2] == task_number:
            start_time, _, previous_task = intervals[-1]
            intervals[-1] = (start_time, end_time, previous_task)
        else:
            intervals.append((end_time - 1, end_time, task_number))

    while completed_tasks < len(tasks):
        while next_event < len(release_events) and release_events[next_event][0] <= current_time:
            _, task_number, deadline, _ = release_events[next_event]
            heapq.heappush(ready, (deadline, task_number))
            next_event += 1

        if ready:
            _, task_number = heapq.heappop(ready)
            remaining[task_number - 1] -= 1
            record_unit(task_number, current_time + 1)

            if remaining[task_number - 1] == 0:
                completion_times[task_number - 1] = current_time + 1
                completed_tasks += 1
            else:
                heapq.heappush(ready, (tasks[task_number - 1][1], task_number))
        else:
            record_unit(0, current_time + 1)

        current_time += 1

    return intervals, completion_times


def main():
    values = list(map(int, sys.stdin.buffer.read().split()))
    if not values:
        raise SystemExit("Expected a task count and task data on standard input.")

    task_count = values[0]
    if not 1 <= task_count <= 100 or len(values) != 1 + 3 * task_count:
        raise SystemExit("Input must contain n followed by exactly n release/deadline/execution triples.")

    tasks = [tuple(values[index : index + 3]) for index in range(1, len(values), 3)]
    if any(
        release_time < 0
        or deadline <= release_time
        or deadline > 10_000
        or not 1 <= execution_time <= 100
        for release_time, deadline, execution_time in tasks
    ):
        raise SystemExit("Each task requires r >= 0, r < d <= 10000, and 1 <= e <= 100.")

    intervals, completion_times = schedule(tasks)
    late_tasks = [
        task_number
        for task_number, ((_, deadline, _), completion_time) in enumerate(
            zip(tasks, completion_times), 1
        )
        if completion_time > deadline
    ]

    output = [str(len(intervals))]
    output.extend(f"{start} {end} {task}" for start, end, task in intervals)
    output.append(" ".join(map(str, [len(late_tasks), *late_tasks])))
    sys.stdout.write("\n".join(output) + "\n")


if __name__ == "__main__":
    main()
