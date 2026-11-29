"""Performance metrics calculations for CPU scheduling and paging."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from core.models import (
    GanttSegment,
    PageStep,
    PagingResult,
    Process,
    ProcessMetrics,
    SchedulingResult,
)


def compute_process_metrics(
    processes: Sequence[Process],
    completion_times: dict[str, int],
    first_starts: dict[str, int],
) -> list[ProcessMetrics]:
    """Compute CT, TAT, WT, and RT for each process in entry order."""
    rows: list[ProcessMetrics] = []
    for proc in processes:
        comp = completion_times[proc.pid]
        tat = comp - proc.arrival
        wt = tat - proc.burst
        rt = first_starts[proc.pid] - proc.arrival
        rows.append(
            ProcessMetrics(
                pid=proc.pid,
                arrival=proc.arrival,
                burst=proc.burst,
                priority=proc.priority,
                completion=comp,
                turnaround=tat,
                waiting=wt,
                response=rt,
            )
        )
    return rows


def build_scheduling_result(
    algorithm: str,
    processes: Sequence[Process],
    gantt: list[GanttSegment],
    completion_times: dict[str, int],
    first_starts: dict[str, int],
) -> SchedulingResult:
    """Aggregate per-process metrics, averages, utilization, and throughput."""
    proc_metrics = compute_process_metrics(processes, completion_times, first_starts)
    count = len(proc_metrics)
    total_elapsed = gantt[-1].end if gantt else 0
    busy_time = sum(seg.duration for seg in gantt if seg.pid != "IDLE")
    cpu_util = (busy_time / total_elapsed * 100.0) if total_elapsed > 0 else 0.0
    throughput = (count / total_elapsed) if total_elapsed > 0 else 0.0

    return SchedulingResult(
        algorithm=algorithm,
        gantt=gantt,
        process_metrics=proc_metrics,
        avg_waiting=sum(m.waiting for m in proc_metrics) / count,
        avg_turnaround=sum(m.turnaround for m in proc_metrics) / count,
        avg_response=sum(m.response for m in proc_metrics) / count,
        cpu_utilization=cpu_util,
        throughput=throughput,
    )


def build_paging_result(algorithm: str, steps: list[PageStep]) -> PagingResult:
    """Summarize total faults, hits, hit ratio, and fault ratio from steps."""
    total = len(steps)
    hits = sum(1 for step in steps if step.hit)
    faults = total - hits
    hit_ratio = (hits / total) if total > 0 else 0.0
    fault_ratio = (faults / total) if total > 0 else 0.0
    return PagingResult(
        algorithm=algorithm,
        steps=steps,
        faults=faults,
        hits=hits,
        hit_ratio=hit_ratio,
        fault_ratio=fault_ratio,
    )


def summarize_scheduling_comparison(
    results: Sequence[SchedulingResult],
) -> list[dict[str, Any]]:
    """Build tabular comparison rows across multiple scheduling algorithms."""
    return [
        {
            "Algorithm": res.algorithm,
            "Avg Waiting Time": round(res.avg_waiting, 2),
            "Avg Turnaround Time": round(res.avg_turnaround, 2),
            "Avg Response Time": round(res.avg_response, 2),
            "CPU Utilization (%)": round(res.cpu_utilization, 2),
            "Throughput": round(res.throughput, 4),
        }
        for res in results
    ]


def best_scheduling_metrics(results: Sequence[SchedulingResult]) -> dict[str, str]:
    """Identify the best-performing algorithm name for each scheduling metric."""
    if not results:
        return {}
    return {
        "Avg Waiting Time": min(results, key=lambda r: r.avg_waiting).algorithm,
        "Avg Turnaround Time": min(results, key=lambda r: r.avg_turnaround).algorithm,
        "Avg Response Time": min(results, key=lambda r: r.avg_response).algorithm,
        "CPU Utilization (%)": max(results, key=lambda r: r.cpu_utilization).algorithm,
        "Throughput": max(results, key=lambda r: r.throughput).algorithm,
    }


def summarize_paging_comparison(results: Sequence[PagingResult]) -> list[dict[str, Any]]:
    """Build tabular comparison rows across multiple page replacement algorithms."""
    return [
        {
            "Algorithm": res.algorithm,
            "Page Faults": res.faults,
            "Page Hits": res.hits,
            "Hit Ratio (%)": round(res.hit_ratio * 100.0, 2),
            "Fault Ratio (%)": round(res.fault_ratio * 100.0, 2),
        }
        for res in results
    ]


def generate_combined_conclusions(
    sched_results: Sequence[SchedulingResult],
    page_results: Sequence[PagingResult],
) -> dict[str, str]:
    """Generate dynamic one-line conclusions directly from computed results."""
    cpu_line = "No CPU scheduling results available."
    if sched_results:
        best_wt = min(sched_results, key=lambda r: r.avg_waiting)
        best_rt = min(sched_results, key=lambda r: r.avg_response)
        if best_wt.algorithm == best_rt.algorithm:
            cpu_line = (
                f"{best_wt.algorithm} achieved the lowest average waiting time "
                f"({best_wt.avg_waiting:.2f}) and lowest response time ({best_rt.avg_response:.2f})."
            )
        else:
            cpu_line = (
                f"{best_wt.algorithm} gave the lowest average waiting time "
                f"({best_wt.avg_waiting:.2f}), while {best_rt.algorithm} gave the "
                f"lowest average response time ({best_rt.avg_response:.2f})."
            )

    mem_line = "No page replacement results available."
    if page_results:
        best_page = min(page_results, key=lambda r: r.faults)
        worst_page = max(page_results, key=lambda r: r.faults)
        mem_line = (
            f"{best_page.algorithm} had the fewest page faults ({best_page.faults}, "
            f"{best_page.hit_ratio * 100:.1f}% hit ratio), compared to "
            f"{worst_page.algorithm} ({worst_page.faults} faults)."
        )

    return {"cpu": cpu_line, "memory": mem_line}
