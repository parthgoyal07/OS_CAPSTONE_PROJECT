"""Sidebar and tab input forms for processes, quantum, pages, and frames."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

SAMPLES_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_inputs.json"


def load_sample_catalog() -> dict[str, Any]:
    """Load preconfigured CPU scheduling and paging scenarios from JSON."""
    with SAMPLES_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def init_session_defaults(catalog: dict[str, Any]) -> None:
    """Populate initial Streamlit session state from the default sample."""
    sched_default = catalog["scheduling_samples"]["Golden Test Case (Default)"]
    page_default = catalog["paging_samples"]["Golden Test Case (Default)"]

    if "process_df" not in st.session_state:
        st.session_state["process_df"] = pd.DataFrame(sched_default["processes"])
    if "quantum" not in st.session_state:
        st.session_state["quantum"] = int(sched_default["quantum"])
    if "ref_string" not in st.session_state:
        st.session_state["ref_string"] = page_default["reference_string"]
    if "num_frames" not in st.session_state:
        st.session_state["num_frames"] = int(page_default["frames"])
    if "max_frames" not in st.session_state:
        st.session_state["max_frames"] = int(page_default["max_frames"])


def apply_scheduling_sample(payload: dict[str, Any]) -> None:
    """Update session state with a preset CPU scheduling scenario."""
    st.session_state["process_df"] = pd.DataFrame(payload["processes"])
    st.session_state["quantum"] = int(payload["quantum"])
    st.session_state.pop("process_editor", None)


def apply_paging_sample(payload: dict[str, Any]) -> None:
    """Update session state with a preset paging scenario."""
    st.session_state["ref_string"] = payload["reference_string"]
    st.session_state["num_frames"] = int(payload["frames"])
    st.session_state["max_frames"] = int(payload["max_frames"])


def render_sample_sidebar(catalog: dict[str, Any]) -> None:
    """Render sidebar sample-loader buttons for quick demo and testing."""
    st.sidebar.header("Sample Scenarios")
    st.sidebar.caption("Load preset inputs for CPU scheduling or paging.")

    st.sidebar.subheader("CPU Scheduling")
    for name, payload in catalog["scheduling_samples"].items():
        st.sidebar.button(
            f"Load: {name}",
            key=f"sched_sample_{name}",
            on_click=apply_scheduling_sample,
            args=(payload,),
            width="stretch",
        )

    st.sidebar.subheader("Virtual Memory")
    for name, payload in catalog["paging_samples"].items():
        st.sidebar.button(
            f"Load: {name}",
            key=f"page_sample_{name}",
            on_click=apply_paging_sample,
            args=(payload,),
            width="stretch",
        )


def dataframe_to_process_rows(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Convert an edited pandas DataFrame into clean dicts for validation."""
    records: list[dict[str, Any]] = []
    for row in df.to_dict(orient="records"):
        cleaned = {k: (None if pd.isna(v) else v) for k, v in row.items()}
        records.append(cleaned)
    return records


def render_scheduling_inputs() -> tuple[list[dict[str, Any]], int]:
    """Render the editable process table and Round Robin quantum control."""
    col_table, col_ctrl = st.columns([3, 1])
    with col_table:
        st.caption("Edit, add, or delete processes below (lower priority number = higher priority).")
        edited_df = st.data_editor(
            st.session_state["process_df"],
            num_rows="dynamic",
            width="stretch",
            key="process_editor",
        )
    with col_ctrl:
        quantum = st.number_input(
            "Round Robin Quantum",
            min_value=1,
            step=1,
            key="quantum",
        )

    return dataframe_to_process_rows(edited_df), int(quantum)


def render_paging_inputs() -> tuple[str, int]:
    """Render reference string and frame count inputs for page replacement."""
    col_ref, col_frames = st.columns([3, 1])
    with col_ref:
        ref_str = st.text_input(
            "Page Reference String (space or comma separated)",
            key="ref_string",
        )
    with col_frames:
        frames = st.number_input(
            "Number of Frames",
            min_value=1,
            max_value=20,
            step=1,
            key="num_frames",
        )
    return ref_str, int(frames)
