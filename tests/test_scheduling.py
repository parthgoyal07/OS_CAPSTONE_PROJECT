"""Tests for CPU scheduling algorithms."""

import pytest

from core.models import Process
from core.scheduling import (
    run_all_schedulers,
    run_fcfs,
    run_priority,
    run_round_robin,
    run_sjf,
)


def _golden_processes() -> list[Process]:
    return [
        Process(pid="P1", arrival=0, burst=5, priority=3),
        Process(pid="P2", arrival=1, burst=3, priority=2),
        Process(pid="P3", arrival=2, burst=8, priority=1),
        Process(pid="P4", arrival=3, burst=6, priority=4),
    ]


def test_golden_fcfs() -> None:
    res = run_fcfs(_golden_processes())
    assert [(s.pid, s.start, s.end) for s in res.gantt] == [
        ("P1", 0, 5),
        ("P2", 5, 8),
        ("P3", 8, 16),
        ("P4", 16, 22),
    ]
    assert res.avg_waiting == pytest.approx(5.75)
    assert res.avg_turnaround == pytest.approx(11.25)
    assert res.avg_response == pytest.approx(5.75)
    assert res.cpu_utilization == pytest.approx(100.0)


def test_golden_sjf() -> None:
    res = run_sjf(_golden_processes())
    assert [(s.pid, s.start, s.end) for s in res.gantt] == [
        ("P1", 0, 5),
        ("P2", 5, 8),
        ("P4", 8, 14),
        ("P3", 14, 22),
    ]
    assert res.avg_waiting == pytest.approx(5.25)
    assert res.avg_turnaround == pytest.approx(10.75)
    assert res.avg_response == pytest.approx(5.25)


def test_golden_priority() -> None:
    res = run_priority(_golden_processes())
    assert [(s.pid, s.start, s.end) for s in res.gantt] == [
        ("P1", 0, 5),
        ("P3", 5, 13),
        ("P2", 13, 16),
        ("P4", 16, 22),
    ]
    assert res.avg_waiting == pytest.approx(7.00)
    assert res.avg_turnaround == pytest.approx(12.50)
    assert res.avg_response == pytest.approx(7.00)


def test_golden_round_robin_q2() -> None:
    res = run_round_robin(_golden_processes(), quantum=2)
    assert [s.pid for s in res.gantt] == [
        "P1", "P2", "P3", "P1", "P4", "P2", "P3", "P1", "P4", "P3", "P4", "P3",
    ]
    assert res.gantt[-1].end == 22
    comp_map = {m.pid: m.completion for m in res.process_metrics}
    assert comp_map == {"P1": 14, "P2": 11, "P3": 22, "P4": 20}
    assert res.avg_waiting == pytest.approx(9.75)
    assert res.avg_turnaround == pytest.approx(15.25)
    assert res.avg_response == pytest.approx(2.00)


def test_single_process_zero_wait() -> None:
    procs = [Process(pid="P1", arrival=0, burst=7, priority=1)]
    for res in run_all_schedulers(procs, quantum=2):
        assert res.avg_waiting == pytest.approx(0.0)
        assert res.avg_turnaround == pytest.approx(7.0)
        assert res.avg_response == pytest.approx(0.0)


def test_idle_gap_before_first_arrival() -> None:
    procs = [Process(pid="P1", arrival=4, burst=6, priority=1)]
    for res in run_all_schedulers(procs, quantum=3):
        assert res.gantt[0].pid == "IDLE"
        assert (res.gantt[0].start, res.gantt[0].end) == (0, 4)
        assert res.cpu_utilization == pytest.approx(60.0)


def test_idle_gap_between_processes() -> None:
    procs = [
        Process(pid="P1", arrival=0, burst=2, priority=1),
        Process(pid="P2", arrival=5, burst=5, priority=1),
    ]
    for res in run_all_schedulers(procs, quantum=2):
        idle_segs = [s for s in res.gantt if s.pid == "IDLE"]
        assert [(s.start, s.end) for s in idle_segs] == [(2, 5)]
        assert res.cpu_utilization == pytest.approx(70.0)


def test_quantum_larger_than_all_bursts_matches_fcfs() -> None:
    procs = _golden_processes()
    fcfs = run_fcfs(procs)
    rr = run_round_robin(procs, quantum=50)
    assert [(s.pid, s.start, s.end) for s in rr.gantt] == [
        (s.pid, s.start, s.end) for s in fcfs.gantt
    ]
    assert rr.avg_waiting == pytest.approx(fcfs.avg_waiting)


def test_quantum_one_produces_unit_slices() -> None:
    procs = [
        Process(pid="P1", arrival=0, burst=3, priority=1),
        Process(pid="P2", arrival=0, burst=2, priority=1),
    ]
    rr = run_round_robin(procs, quantum=1)
    assert all(s.duration == 1 for s in rr.gantt)
    assert len(rr.gantt) == 5
