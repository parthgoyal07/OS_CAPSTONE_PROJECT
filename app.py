"""OS Capstone Simulator — Streamlit entry point."""

from __future__ import annotations

import streamlit as st

from core.analysis import sweep_frames
from core.metrics import generate_combined_conclusions
from core.models import PagingResult, SchedulingResult
from core.paging import run_all_paging
from core.scheduling import run_all_schedulers
from core.validators import ValidationError, validate_processes, validate_quantum
from ui.charts import (
    _pid_color_map,
    build_gantt_chart,
    build_paging_comparison_chart,
    build_scheduling_comparison_chart,
    build_thrashing_chart,
)
from ui.inputs import (
    apply_paging_sample,
    init_session_defaults,
    load_sample_catalog,
    render_paging_inputs,
    render_sample_sidebar,
    render_scheduling_inputs,
)
from ui.tables import (
    export_paging_csv,
    export_scheduling_csv,
    paging_comparison_df,
    process_metrics_to_df,
    style_paging_steps,
    style_scheduling_comparison,
)


def _compute_scheduling(rows: list[dict], quantum: int) -> tuple[list[SchedulingResult], str | None]:
    """Validate scheduling inputs and run all four CPU schedulers."""
    try:
        processes = validate_processes(rows)
        valid_q = validate_quantum(quantum)
        return run_all_schedulers(processes, valid_q), None
    except ValidationError as exc:
        return [], str(exc)


def _compute_paging(ref_str: str, frames: int) -> tuple[list[PagingResult], str | None]:
    """Validate paging inputs and run FIFO, LRU, and Optimal."""
    try:
        return run_all_paging(ref_str, frames), None
    except ValidationError as exc:
        return [], str(exc)


def _render_cpu_tab(results: list[SchedulingResult], error: str | None) -> None:
    """Render Gantt charts, per-process tables, and scheduler comparison."""
    if error:
        st.error(error)
        return
    if not results:
        return

    color_map = _pid_color_map(results)
    for res in results:
        st.subheader(res.algorithm)
        st.plotly_chart(build_gantt_chart(res, color_map), width="stretch")
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Avg Waiting", f"{res.avg_waiting:.2f}")
        c2.metric("Avg Turnaround", f"{res.avg_turnaround:.2f}")
        c3.metric("Avg Response", f"{res.avg_response:.2f}")
        c4.metric("CPU Utilization", f"{res.cpu_utilization:.1f}%")
        c5.metric("Throughput", f"{res.throughput:.3f}")
        st.dataframe(process_metrics_to_df(res), width="stretch", hide_index=True)

    st.divider()
    st.subheader("Side-by-Side Comparison (Best per Metric Highlighted)")
    st.dataframe(style_scheduling_comparison(results), width="stretch", hide_index=True)
    st.plotly_chart(build_scheduling_comparison_chart(results), width="stretch")


def _render_paging_tab(results: list[PagingResult], error: str | None) -> None:
    """Render frame tables with HIT/FAULT colors and paging comparison."""
    if error:
        st.error(error)
        return
    if not results:
        return

    cols = st.columns(len(results))
    for col, res in zip(cols, results):
        with col:
            st.subheader(res.algorithm)
            m1, m2 = st.columns(2)
            m1.metric("Page Faults", res.faults)
            m2.metric("Page Hits", res.hits)
            m3, m4 = st.columns(2)
            m3.metric("Hit Ratio", f"{res.hit_ratio * 100:.1f}%")
            m4.metric("Fault Ratio", f"{res.fault_ratio * 100:.1f}%")
            st.dataframe(style_paging_steps(res), width="stretch", hide_index=True)

    st.divider()
    st.subheader("Page Replacement Comparison")
    st.dataframe(paging_comparison_df(results), width="stretch", hide_index=True)
    st.plotly_chart(build_paging_comparison_chart(results), width="stretch")


def _render_thrashing_tab(ref_str: str, catalog: dict) -> None:
    """Render the frame-sweep thrashing chart and Belady's anomaly detector."""
    col_slider, col_btn = st.columns([3, 1])
    with col_slider:
        max_frames = st.slider(
            "Maximum Frames to Sweep (1..N)",
            min_value=2,
            max_value=12,
            key="max_frames",
        )
    with col_btn:
        st.write("")
        st.button(
            "Load Belady Example",
            key="load_belady_btn",
            on_click=apply_paging_sample,
            args=(catalog["paging_samples"]["Belady's Anomaly Classic"],),
            width="stretch",
        )

    try:
        sweep = sweep_frames(ref_str, max_frames)
    except ValidationError as exc:
        st.error(str(exc))
        return

    st.plotly_chart(build_thrashing_chart(sweep), width="stretch")
    if sweep.belady_anomalies:
        details = "; ".join(
            f"{a.algorithm}: faults rose from {a.faults_before} ({a.frames_before} frames) "
            f"to {a.faults_after} ({a.frames_after} frames)"
            for a in sweep.belady_anomalies
        )
        st.warning(f"Belady's Anomaly detected! {details}")
    else:
        st.success("No Belady's anomaly detected in frames 1..N for this reference string.")


def _render_combined_tab(
    sched_results: list[SchedulingResult],
    sched_error: str | None,
    page_results: list[PagingResult],
    page_error: str | None,
) -> None:
    """Render CPU + Memory summaries, auto conclusions, and CSV exports."""
    if sched_error:
        st.error(f"CPU Scheduling input error: {sched_error}")
    if page_error:
        st.error(f"Virtual Memory input error: {page_error}")
    if not sched_results or not page_results:
        return

    conclusions = generate_combined_conclusions(sched_results, page_results)
    st.info(f"**CPU Conclusion:** {conclusions['cpu']}")
    st.info(f"**Memory Conclusion:** {conclusions['memory']}")

    col_cpu, col_mem = st.columns(2)
    with col_cpu:
        st.subheader("CPU Scheduling Summary")
        st.dataframe(style_scheduling_comparison(sched_results), width="stretch", hide_index=True)
        st.download_button(
            "Download Scheduling CSV",
            data=export_scheduling_csv(sched_results),
            file_name="scheduling_results.csv",
            mime="text/csv",
            width="stretch",
        )
    with col_mem:
        st.subheader("Page Replacement Summary")
        st.dataframe(paging_comparison_df(page_results), width="stretch", hide_index=True)
        st.download_button(
            "Download Paging CSV",
            data=export_paging_csv(page_results),
            file_name="paging_results.csv",
            mime="text/csv",
            width="stretch",
        )


def main() -> None:
    """Configure page layout, load inputs, and render all four simulator tabs."""
    st.set_page_config(page_title="OS Capstone Simulator", layout="wide")
    st.title("OS Capstone Simulator: CPU Scheduling + Virtual Memory")
    st.caption("Interactive simulator comparing CPU schedulers and page replacement policies.")

    catalog = load_sample_catalog()
    init_session_defaults(catalog)
    render_sample_sidebar(catalog)

    tab_cpu, tab_page, tab_thrash, tab_report = st.tabs(
        ["CPU Scheduling", "Page Replacement", "Thrashing & Belady", "Combined Report"]
    )

    with tab_cpu:
        rows, quantum = render_scheduling_inputs()
    with tab_page:
        ref_str, frames = render_paging_inputs()

    sched_results, sched_error = _compute_scheduling(rows, quantum)
    page_results, page_error = _compute_paging(ref_str, frames)

    with tab_cpu:
        _render_cpu_tab(sched_results, sched_error)
    with tab_page:
        _render_paging_tab(page_results, page_error)
    with tab_thrash:
        _render_thrashing_tab(ref_str, catalog)
    with tab_report:
        _render_combined_tab(sched_results, sched_error, page_results, page_error)


if __name__ == "__main__":
    main()
