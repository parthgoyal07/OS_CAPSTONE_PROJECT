"""Table rendering helpers including color-coded paging frame tables."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import pandas as pd

from core.metrics import (
    best_scheduling_metrics,
    summarize_paging_comparison,
    summarize_scheduling_comparison,
)
from core.models import PagingResult, SchedulingResult


def process_metrics_to_df(result: SchedulingResult) -> pd.DataFrame:
    """Convert per-process scheduling metrics into a display DataFrame."""
    return pd.DataFrame(
        [
            {
                "PID": m.pid,
                "Arrival": m.arrival,
                "Burst": m.burst,
                "Priority": m.priority,
                "Completion": m.completion,
                "Turnaround": m.turnaround,
                "Waiting": m.waiting,
                "Response": m.response,
            }
            for m in result.process_metrics
        ]
    )


def scheduling_comparison_df(results: Sequence[SchedulingResult]) -> pd.DataFrame:
    """Create a comparison DataFrame across all scheduling algorithms."""
    return pd.DataFrame(summarize_scheduling_comparison(results))


def style_scheduling_comparison(results: Sequence[SchedulingResult]) -> Any:
    """Highlight the best algorithm value for each metric column."""
    df = scheduling_comparison_df(results)
    best = best_scheduling_metrics(results)

    def _highlight_col(col: pd.Series) -> list[str]:
        target_algo = best.get(str(col.name))
        if not target_algo:
            return [""] * len(col)
        return [
            "background-color: #dcfce7; color: #14532d; font-weight: 600;"
            if df.loc[idx, "Algorithm"] == target_algo
            else ""
            for idx in col.index
        ]

    return df.style.apply(_highlight_col, axis=0).format(
        {
            "Avg Waiting Time": "{:.2f}",
            "Avg Turnaround Time": "{:.2f}",
            "Avg Response Time": "{:.2f}",
            "CPU Utilization (%)": "{:.2f}",
            "Throughput": "{:.4f}",
        }
    )


def paging_steps_to_df(result: PagingResult) -> pd.DataFrame:
    """Convert step-by-step page replacement records into a DataFrame."""
    num_frames = len(result.steps[0].frames) if result.steps else 0
    rows = []
    for step in result.steps:
        row: dict[str, Any] = {"Step": step.step, "Page": step.page}
        for i in range(num_frames):
            val = step.frames[i]
            row[f"Frame {i + 1}"] = "-" if val is None else str(val)
        row["Status"] = "HIT" if step.hit else "FAULT"
        row["Evicted"] = "-" if step.evicted is None else str(step.evicted)
        rows.append(row)
    return pd.DataFrame(rows)


def style_paging_steps(result: PagingResult) -> Any:
    """Color-code step rows green for HIT and red for FAULT."""
    df = paging_steps_to_df(result)

    def _color_row(row: pd.Series) -> list[str]:
        if row["Status"] == "HIT":
            style = "background-color: #dcfce7; color: #14532d;"
        else:
            style = "background-color: #fee2e2; color: #7f1d1d;"
        return [style] * len(row)

    return df.style.apply(_color_row, axis=1)


def paging_comparison_df(results: Sequence[PagingResult]) -> pd.DataFrame:
    """Create a comparison DataFrame across FIFO, LRU, and Optimal."""
    return pd.DataFrame(summarize_paging_comparison(results))


def export_scheduling_csv(results: Sequence[SchedulingResult]) -> str:
    """Serialize per-process metrics for all scheduling algorithms to CSV."""
    frames = []
    for res in results:
        df = process_metrics_to_df(res)
        df.insert(0, "Algorithm", res.algorithm)
        frames.append(df)
    combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    return combined.to_csv(index=False)


def export_paging_csv(results: Sequence[PagingResult]) -> str:
    """Serialize step-by-step paging traces for all algorithms to CSV."""
    frames = []
    for res in results:
        df = paging_steps_to_df(res)
        df.insert(0, "Algorithm", res.algorithm)
        frames.append(df)
    combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    return combined.to_csv(index=False)
