"""Plotly visualizations for Gantt charts, comparisons, and thrashing curves."""

from __future__ import annotations

from collections.abc import Sequence

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from core.models import FrameSweepResult, PagingResult, SchedulingResult

_PALETTE = [
    "#2563eb",
    "#16a34a",
    "#ea580c",
    "#9333ea",
    "#0891b2",
    "#db2777",
    "#ca8a04",
    "#4f46e5",
]
_IDLE_COLOR = "#9ca3af"


def _pid_color_map(results: Sequence[SchedulingResult]) -> dict[str, str]:
    """Assign a consistent color to each PID and grey to IDLE."""
    pids: list[str] = []
    for res in results:
        for seg in res.gantt:
            if seg.pid != "IDLE" and seg.pid not in pids:
                pids.append(seg.pid)
    color_map = {pid: _PALETTE[i % len(_PALETTE)] for i, pid in enumerate(pids)}
    color_map["IDLE"] = _IDLE_COLOR
    return color_map


def build_gantt_chart(
    result: SchedulingResult,
    color_map: dict[str, str] | None = None,
) -> go.Figure:
    """Create a horizontal Plotly Gantt timeline including IDLE intervals."""
    colors = color_map or _pid_color_map([result])
    fig = go.Figure()
    seen_legend: set[str] = set()

    for seg in result.gantt:
        show_legend = seg.pid not in seen_legend
        seen_legend.add(seg.pid)
        fig.add_trace(
            go.Bar(
                x=[seg.duration],
                y=[result.algorithm],
                base=[seg.start],
                orientation="h",
                name=seg.pid,
                legendgroup=seg.pid,
                showlegend=show_legend,
                marker=dict(
                    color=colors.get(seg.pid, "#475569"),
                    line=dict(color="#ffffff", width=1),
                ),
                text=f"{seg.pid}<br>{seg.start}–{seg.end}",
                textposition="inside",
                insidetextanchor="middle",
                hovertemplate=(
                    f"<b>{seg.pid}</b><br>Start: {seg.start}<br>"
                    f"End: {seg.end}<br>Duration: {seg.duration}<extra></extra>"
                ),
            )
        )

    max_end = result.gantt[-1].end if result.gantt else 1
    fig.update_layout(
        title=f"{result.algorithm} Gantt Chart",
        barmode="overlay",
        height=190,
        margin=dict(l=20, r=20, t=40, b=30),
        xaxis=dict(title="Time", range=[0, max_end], dtick=max(1, max_end // 15)),
        yaxis=dict(showticklabels=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="right", x=1),
    )
    return fig


def build_scheduling_comparison_chart(results: Sequence[SchedulingResult]) -> go.Figure:
    """Create a grouped bar chart comparing WT, TAT, and RT across schedulers."""
    rows = []
    for res in results:
        rows.extend(
            [
                {"Algorithm": res.algorithm, "Metric": "Avg Waiting Time", "Value": res.avg_waiting},
                {"Algorithm": res.algorithm, "Metric": "Avg Turnaround Time", "Value": res.avg_turnaround},
                {"Algorithm": res.algorithm, "Metric": "Avg Response Time", "Value": res.avg_response},
            ]
        )
    df = pd.DataFrame(rows)
    fig = px.bar(
        df,
        x="Algorithm",
        y="Value",
        color="Metric",
        barmode="group",
        title="CPU Scheduling Metrics Comparison",
        text_auto=".2f",
    )
    fig.update_layout(yaxis_title="Time Units", margin=dict(l=20, r=20, t=45, b=20))
    return fig


def build_paging_comparison_chart(results: Sequence[PagingResult]) -> go.Figure:
    """Create a grouped bar chart comparing faults and hits across paging algorithms."""
    rows = []
    for res in results:
        rows.extend(
            [
                {"Algorithm": res.algorithm, "Outcome": "Page Faults", "Count": res.faults},
                {"Algorithm": res.algorithm, "Outcome": "Page Hits", "Count": res.hits},
            ]
        )
    df = pd.DataFrame(rows)
    fig = px.bar(
        df,
        x="Algorithm",
        y="Count",
        color="Outcome",
        barmode="group",
        color_discrete_map={"Page Faults": "#dc2626", "Page Hits": "#16a34a"},
        title="Page Faults vs Hits Comparison",
        text_auto=True,
    )
    fig.update_layout(yaxis_title="Count", margin=dict(l=20, r=20, t=45, b=20))
    return fig


def build_thrashing_chart(sweep: FrameSweepResult) -> go.Figure:
    """Plot page faults vs frame count (1..N) for FIFO, LRU, and Optimal."""
    fig = go.Figure()
    line_styles = {
        "FIFO": dict(color="#dc2626", width=3),
        "LRU": dict(color="#2563eb", width=3),
        "Optimal": dict(color="#16a34a", width=3),
    }
    for algo, faults in sweep.faults_by_algorithm.items():
        fig.add_trace(
            go.Scatter(
                x=sweep.frame_counts,
                y=faults,
                mode="lines+markers",
                name=algo,
                line=line_styles.get(algo, dict(width=2)),
            )
        )
    fig.update_layout(
        title="Thrashing & Frame Sweep: Page Faults vs Number of Frames",
        xaxis=dict(title="Number of Frames", dtick=1),
        yaxis=dict(title="Page Faults", rangemode="tozero"),
        margin=dict(l=20, r=20, t=45, b=20),
    )
    return fig
