"""Tests for metrics and analysis helpers."""

import pytest

from core.analysis import detect_belady_anomalies, sweep_frames
from core.metrics import (
    best_scheduling_metrics,
    generate_combined_conclusions,
    summarize_paging_comparison,
    summarize_scheduling_comparison,
)
from core.models import Process
from core.paging import run_all_paging
from core.scheduling import run_all_schedulers


def test_scheduling_comparison_and_best_metrics() -> None:
    procs = [
        Process(pid="P1", arrival=0, burst=5, priority=3),
        Process(pid="P2", arrival=1, burst=3, priority=2),
        Process(pid="P3", arrival=2, burst=8, priority=1),
        Process(pid="P4", arrival=3, burst=6, priority=4),
    ]
    results = run_all_schedulers(procs, quantum=2)
    table = summarize_scheduling_comparison(results)
    assert len(table) == 4
    best = best_scheduling_metrics(results)
    assert best["Avg Waiting Time"] == "SJF"
    assert best["Avg Turnaround Time"] == "SJF"
    assert best["Avg Response Time"] == "Round Robin"


def test_paging_comparison_summary() -> None:
    results = run_all_paging("7 0 1 2 0 3 0 4 2 3", num_frames=3)
    rows = summarize_paging_comparison(results)
    assert [r["Page Faults"] for r in rows] == [9, 8, 6]
    assert [r["Hit Ratio (%)"] for r in rows] == [10.0, 20.0, 40.0]


def test_combined_conclusions_are_dynamic() -> None:
    procs = [
        Process(pid="P1", arrival=0, burst=5, priority=3),
        Process(pid="P2", arrival=1, burst=3, priority=2),
        Process(pid="P3", arrival=2, burst=8, priority=1),
        Process(pid="P4", arrival=3, burst=6, priority=4),
    ]
    sched_res = run_all_schedulers(procs, quantum=2)
    page_res = run_all_paging("7 0 1 2 0 3 0 4 2 3", num_frames=3)
    c1 = generate_combined_conclusions(sched_res, page_res)
    assert "SJF" in c1["cpu"]
    assert "5.25" in c1["cpu"]
    assert "Optimal" in c1["memory"]
    assert "6" in c1["memory"]

    # Change inputs and confirm conclusion updates dynamically
    procs2 = [Process(pid="A", arrival=0, burst=4, priority=1)]
    sched_res2 = run_all_schedulers(procs2, quantum=2)
    page_res2 = run_all_paging("1 1 1 1", num_frames=2)
    c2 = generate_combined_conclusions(sched_res2, page_res2)
    assert c2 != c1
    assert "0.00" in c2["cpu"]
    assert "1" in c2["memory"]


def test_detect_belady_anomalies_and_sweep_bounds() -> None:
    anomalies = detect_belady_anomalies("FIFO", [1, 2, 3, 4], [10, 8, 7, 9])
    assert len(anomalies) == 1
    assert (anomalies[0].frames_before, anomalies[0].frames_after) == (3, 4)

    sweep = sweep_frames("7 0 1 2 0 3 0 4 2 3", max_frames=4)
    assert sweep.frame_counts == [1, 2, 3, 4]
    assert sweep.faults_by_algorithm["FIFO"][2] == 9
    assert sweep.faults_by_algorithm["LRU"][2] == 8
    assert sweep.faults_by_algorithm["Optimal"][2] == 6


def test_performance_under_one_second_for_max_workload() -> None:
    import time

    procs = [Process(pid=f"P{i}", arrival=i % 10, burst=(i % 7) + 1, priority=i % 5) for i in range(50)]
    pages = [(i * 3 + 1) % 20 for i in range(200)]

    start = time.perf_counter()
    sched = run_all_schedulers(procs, quantum=3)
    paging = run_all_paging(pages, num_frames=5)
    sweep = sweep_frames(pages, max_frames=6)
    elapsed = time.perf_counter() - start

    assert len(sched) == 4
    assert len(paging) == 3
    assert len(sweep.frame_counts) == 6
    assert elapsed < 1.0


def test_core_modules_do_not_import_ui_libraries() -> None:
    from pathlib import Path

    core_dir = Path(__file__).resolve().parent.parent / "core"
    for py_file in core_dir.glob("*.py"):
        text = py_file.read_text(encoding="utf-8")
        assert "streamlit" not in text
        assert "plotly" not in text
        assert "pandas" not in text


def test_streamlit_app_renders_golden_metrics_and_handles_bad_input() -> None:
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    app_path = Path(__file__).resolve().parent.parent / "app.py"
    at = AppTest.from_file(app_path, default_timeout=15)
    at.run()
    assert not at.exception

    metric_pairs = [(m.label, m.value) for m in at.metric]
    assert ("Avg Waiting", "5.75") in metric_pairs
    assert ("Avg Waiting", "5.25") in metric_pairs
    assert ("Avg Waiting", "7.00") in metric_pairs
    assert ("Avg Waiting", "9.75") in metric_pairs
    assert ("Page Faults", "9") in metric_pairs
    assert ("Page Faults", "8") in metric_pairs
    assert ("Page Faults", "6") in metric_pairs
    assert any("SJF" in info.value and "5.25" in info.value for info in at.info)

    # Click "Load Belady Example" button and verify Belady warning renders
    belady_btn = next(b for b in at.button if "Belady" in b.label)
    belady_btn.click().run()
    assert not at.exception
    assert any("Belady's Anomaly detected" in w.value for w in at.warning)

    # Enter invalid reference string and verify friendly error (no exception)
    at.text_input(key="ref_string").set_value("7 a 2").run()
    assert not at.exception
    assert any("Page reference #2" in err.value for err in at.error)
