"""Tests for virtual memory page replacement algorithms."""

import random

import pytest

from core.analysis import sweep_frames
from core.paging import run_all_paging, run_fifo, run_lru, run_optimal


def test_golden_paging_counts() -> None:
    ref = "7 0 1 2 0 3 0 4 2 3"
    fifo, lru, opt = run_all_paging(ref, num_frames=3)

    assert (fifo.faults, fifo.hits) == (9, 1)
    assert fifo.hit_ratio == pytest.approx(0.10)

    assert (lru.faults, lru.hits) == (8, 2)
    assert lru.hit_ratio == pytest.approx(0.20)

    assert (opt.faults, opt.hits) == (6, 4)
    assert opt.hit_ratio == pytest.approx(0.40)


def test_belady_anomaly_golden() -> None:
    ref = "1 2 3 4 1 2 5 1 2 3 4 5"
    assert run_fifo(ref, 3).faults == 9
    assert run_fifo(ref, 4).faults == 10

    sweep = sweep_frames(ref, max_frames=5)
    fifo_anomalies = [a for a in sweep.belady_anomalies if a.algorithm == "FIFO"]
    assert len(fifo_anomalies) == 1
    assert fifo_anomalies[0].frames_before == 3
    assert fifo_anomalies[0].faults_before == 9
    assert fifo_anomalies[0].frames_after == 4
    assert fifo_anomalies[0].faults_after == 10

    non_fifo_anomalies = [a for a in sweep.belady_anomalies if a.algorithm != "FIFO"]
    assert non_fifo_anomalies == []


def test_optimal_never_worse_than_fifo_or_lru() -> None:
    rng = random.Random(42)
    for _ in range(15):
        pages = [rng.randint(0, 9) for _ in range(40)]
        for frames in (2, 3, 4, 5):
            fifo = run_fifo(pages, frames)
            lru = run_lru(pages, frames)
            opt = run_optimal(pages, frames)
            assert opt.faults <= lru.faults
            assert opt.faults <= fifo.faults


def test_single_frame_faults_every_page_change() -> None:
    pages = [1, 1, 2, 2, 3, 1]
    for res in run_all_paging(pages, num_frames=1):
        assert res.faults == 4
        assert res.hits == 2


def test_frames_at_least_distinct_pages() -> None:
    pages = [4, 2, 4, 7, 2, 9, 7]
    distinct = len(set(pages))
    for res in run_all_paging(pages, num_frames=distinct):
        assert res.faults == distinct
        assert all(step.evicted is None for step in res.steps)


def test_optimal_eviction_tie_breaks_by_earliest_loaded() -> None:
    # Pages 1, 2, 3 are loaded in order; none of 1 or 2 are used again after page 4.
    res = run_optimal("1 2 3 4", num_frames=3)
    assert res.steps[-1].evicted == 1
