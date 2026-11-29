"""CPU scheduling algorithms: FCFS, SJF, Priority, and Round Robin."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Sequence

from core.metrics import build_scheduling_result
from core.models import GanttSegment, Process, SchedulingResult
from core.validators import validate_processes, validate_quantum


def _run_non_preemptive(
    algorithm: str,
    processes: Sequence[Process],
    key_fn: Callable[[Process, int], tuple],
) -> SchedulingResult:
    """Execute a non-preemptive scheduler using the supplied ready-queue key."""
    validated = validate_processes(processes)
    pending = [(idx, proc) for idx, proc in enumerate(validated)]
    pending.sort(key=lambda pair: (pair[1].arrival, pair[0]))

    gantt: list[GanttSegment] = []
    completion: dict[str, int] = {}
    first_start: dict[str, int] = {}
    ready: list[tuple[int, Process]] = []
    time = 0

    while pending or ready:
        while pending and pending[0][1].arrival <= time:
            ready.append(pending.pop(0))
        if not ready:
            next_arrival = pending[0][1].arrival
            gantt.append(GanttSegment(pid="IDLE", start=time, end=next_arrival))
            time = next_arrival
            continue
        ready.sort(key=lambda pair: key_fn(pair[1], pair[0]))
        _, proc = ready.pop(0)
        first_start[proc.pid] = time
        end_time = time + proc.burst
        gantt.append(GanttSegment(pid=proc.pid, start=time, end=end_time))
        completion[proc.pid] = end_time
        time = end_time

    return build_scheduling_result(algorithm, validated, gantt, completion, first_start)


def run_fcfs(processes: Sequence[Process]) -> SchedulingResult:
    """Run First-Come First-Served scheduling (ties broken by entry order)."""
    return _run_non_preemptive(
        "FCFS",
        processes,
        lambda proc, entry_idx: (proc.arrival, entry_idx),
    )


def run_sjf(processes: Sequence[Process]) -> SchedulingResult:
    """Run non-preemptive Shortest Job First (ties: arrival, then PID)."""
    return _run_non_preemptive(
        "SJF",
        processes,
        lambda proc, _idx: (proc.burst, proc.arrival, proc.pid),
    )


def run_priority(processes: Sequence[Process]) -> SchedulingResult:
    """Run non-preemptive Priority scheduling (lower number = higher priority)."""
    return _run_non_preemptive(
        "Priority",
        processes,
        lambda proc, _idx: (proc.priority, proc.arrival, proc.pid),
    )


def run_round_robin(processes: Sequence[Process], quantum: int) -> SchedulingResult:
    """Run Round Robin scheduling; new arrivals enqueue before pre-empted jobs."""
    validated = validate_processes(processes)
    q = validate_quantum(quantum)
    ordered = sorted(enumerate(validated), key=lambda pair: (pair[1].arrival, pair[0]))

    remaining = {proc.pid: proc.burst for proc in validated}
    completion: dict[str, int] = {}
    first_start: dict[str, int] = {}
    gantt: list[GanttSegment] = []
    queue: deque[Process] = deque()
    idx, total = 0, len(ordered)
    time = 0

    while idx < total or queue:
        while idx < total and ordered[idx][1].arrival <= time:
            queue.append(ordered[idx][1])
            idx += 1
        if not queue:
            next_arrival = ordered[idx][1].arrival
            gantt.append(GanttSegment(pid="IDLE", start=time, end=next_arrival))
            time = next_arrival
            continue

        proc = queue.popleft()
        first_start.setdefault(proc.pid, time)
        slice_len = min(q, remaining[proc.pid])
        end_time = time + slice_len
        gantt.append(GanttSegment(pid=proc.pid, start=time, end=end_time))
        remaining[proc.pid] -= slice_len
        time = end_time

        while idx < total and ordered[idx][1].arrival <= time:
            queue.append(ordered[idx][1])
            idx += 1
        if remaining[proc.pid] > 0:
            queue.append(proc)
        else:
            completion[proc.pid] = time

    return build_scheduling_result("Round Robin", validated, gantt, completion, first_start)


def run_all_schedulers(
    processes: Sequence[Process],
    quantum: int,
) -> list[SchedulingResult]:
    """Run FCFS, SJF, Priority, and Round Robin on the same process list."""
    return [
        run_fcfs(processes),
        run_sjf(processes),
        run_priority(processes),
        run_round_robin(processes, quantum),
    ]
