<div align="center">

<img src="docs/screenshots/banner.png" alt="CPU Scheduling & Virtual Memory Simulator" width="820" />

<br />
<br />

An interactive simulator that shows how an operating system schedules processes on the CPU and manages virtual memory pages, one step at a time.

<br />

![Tests](https://img.shields.io/badge/TESTS-41%20PASSING-22c55e?style=flat-square)
![Python](https://img.shields.io/badge/PYTHON-3.10%2B-3776ab?style=flat-square)
![Streamlit](https://img.shields.io/badge/STREAMLIT-1.67-ff4b4b?style=flat-square)
![Plotly](https://img.shields.io/badge/PLOTLY-7.2-3f4f75?style=flat-square)
![Pandas](https://img.shields.io/badge/PANDAS-3.1-150458?style=flat-square)
![Core](https://img.shields.io/badge/CORE-PURE%20PYTHON-0ea5e9?style=flat-square)

<br />

[Screenshots](#screenshots) · [What it shows](#what-it-shows) · [Algorithms](#algorithms) · [Getting started](#getting-started) · [How it is built](#how-it-is-built) · [Limitations](#limitations)

</div>

---

## Overview

An operating system continuously decides which ready process gets the CPU next and which virtual memory page stays in physical frames, and those choices directly control waiting times and page-fault overhead. This project makes both decisions visible. You edit a workload of processes or a page reference string, inspect every scheduling Gantt timeline and frame-replacement step, and compare all algorithms side by side on the exact same input.

The simulator pairs a pure-Python engine (`core/`) with a four-tab Streamlit and Plotly interface (`ui/`, `app.py`). A dedicated Thrashing & Belady lab sweeps frame counts from `1..N` to expose FIFO's Belady anomaly live, while a Combined Report tab generates dynamic conclusions and exports CSV tables.

---

## Screenshots

<div align="center">
  <img src="docs/screenshots/01_cpu_scheduling.png" alt="CPU Scheduling Tab" width="820" />
  <br />
  <sub><em>CPU Scheduling: editable process table, Round Robin quantum, Gantt chart with IDLE gap support, and per-algorithm metrics.</em></sub>
</div>

<br />

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/02_cpu_comparison.png" alt="Side-by-Side CPU Comparison" />
      <br />
      <sub><em>Side-by-side comparison: best algorithm highlighted per metric with a grouped bar chart.</em></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/03_page_replacement.png" alt="Page Replacement Frame Tables" />
      <br />
      <sub><em>Page Replacement: FIFO, LRU, and Optimal step tables with green HIT and red FAULT rows.</em></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/04_thrashing_belady.png" alt="Thrashing and Belady's Anomaly" />
      <br />
      <sub><em>Thrashing &amp; Belady: faults-vs-frames curve flagging FIFO rising from 9 to 10 faults at 4 frames.</em></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/05_combined_report.png" alt="Combined Report and CSV Export" />
      <br />
      <sub><em>Combined Report: auto-generated CPU &amp; Memory conclusions with CSV download buttons.</em></sub>
    </td>
  </tr>
</table>

---

## What it shows

| Area | What you see |
|---|---|
| **Process table** | Editable `PID`, `Arrival`, `Burst`, and `Priority` table (`st.data_editor`) with add, edit, and delete support. |
| **Gantt charts** | Horizontal Plotly timelines for FCFS, SJF, Priority, and Round Robin with consistent per-PID colors and grey `IDLE` gaps. |
| **Scheduler metrics** | Per-process completion, turnaround, waiting, and response times, averages, CPU utilization %, throughput, and highlighted winners. |
| **Page replacement** | Step-by-step frame slots for FIFO, LRU, and Optimal with green `HIT` / red `FAULT` rows, evicted pages, and hit/fault ratios. |
| **Thrashing & Belady** | Frame sweep (`1..N`) plotted as faults vs. frames, plus an automatic warning whenever FIFO faults increase with more frames. |
| **Combined report** | CPU and Memory summary tables side by side, dynamic one-line conclusions, and `scheduling_results.csv` / `paging_results.csv` exports. |

---

## Algorithms

| Algorithm | Behaviour | Options / Tie-Breaking |
|---|---|---|
| **FCFS** | First come, first served. Non-preemptive. | Tie broken by table entry order |
| **SJF** | Shortest job first. Non-preemptive. | Tie broken by arrival time, then PID |
| **Priority** | Highest priority runs first (lower number = higher priority). Non-preemptive. | Tie broken by arrival time, then PID |
| **Round Robin** | Each process runs for up to one time quantum, then re-queues. | Configurable quantum (`>= 1`); arrivals at slice end enqueue first |
| **FIFO** | Evicts the page loaded into memory earliest. | Configurable frames (`1–20`); can show Belady's anomaly |
| **LRU** | Evicts the page whose most recent reference is oldest. | Configurable frames (`1–20`) |
| **Optimal** | Evicts the page referenced farthest in the future. | If multiple are never reused, evicts earliest loaded |

The simulation engine is a pure Python package with no UI dependencies, so every result and tie-breaking rule can be verified directly with the unit tests in `tests/` and pseudocode in [`docs/algorithms.md`](docs/algorithms.md).

---

## Getting started

Requires **Python 3.10** or newer.

```bash
git clone https://github.com/parthgoyal07/OS_CAPSTONE_PROJECT.git
cd OS_CAPSTONE_PROJECT
python -m venv .venv
.\.venv\Scripts\Activate.ps1      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py              # http://localhost:8501
```

| Command | Purpose |
|---|---|
| `streamlit run app.py` | Launch the interactive 4-tab simulator at `http://localhost:8501` |
| `pytest -v` | Run the full pytest suite (41 unit, golden, validation, and UI tests) |

Preset workloads in `data/sample_inputs.json` can be loaded in one click from the sidebar, including the golden CPU/paging scenarios, idle-gap demo, convoy-effect demo, and Belady's anomaly classic (`1 2 3 4 1 2 5 1 2 3 4 5`). Invalid inputs raise `ValidationError` and render friendly `st.error` banners instead of stack traces.

---

## How it is built

| Layer | Path | Role |
|---|---|---|
| **Models** | `core/models.py` | Frozen dataclasses for processes, Gantt segments, paging steps, and sweeps. |
| **Validators** | `core/validators.py` | Strict integer parsing and `ValidationError` checks for all inputs. |
| **Scheduling** | `core/scheduling.py` | FCFS, SJF, Priority, and Round Robin schedulers with explicit `IDLE` segments. |
| **Paging** | `core/paging.py` | FIFO, LRU, and Optimal page replacement engines with full step traces. |
| **Metrics** | `core/metrics.py` | Averages, CPU utilization, throughput, comparisons, and dynamic conclusions. |
| **Analysis** | `core/analysis.py` | Frame sweep (`1..N`) and Belady's anomaly detection. |
| **UI** | `ui/`, `app.py` | Sidebar sample loaders, `st.data_editor`, Plotly charts, styled tables, and CSV export. |

`core/` uses standard-library Python and dataclasses only—no `streamlit`, `plotly`, or `pandas` imports—enforced by an automated test in `tests/test_metrics.py`. Detailed algorithm pseudocode and the full 26-scenario test matrix live in [`docs/algorithms.md`](docs/algorithms.md) and [`docs/test_cases.md`](docs/test_cases.md).

```text
OS_CAPSTONE_PROJECT/
├── app.py                   # Streamlit entry point and 4-tab layout
├── core/
│   ├── models.py            # Simulation dataclasses
│   ├── validators.py        # Input validation and ValidationError
│   ├── scheduling.py        # FCFS, SJF, Priority, Round Robin
│   ├── paging.py            # FIFO, LRU, Optimal
│   ├── metrics.py           # Averages, comparisons, dynamic conclusions
│   └── analysis.py          # Frame sweep and Belady's anomaly detector
├── ui/
│   ├── inputs.py            # Sidebar presets, process editor, quantum/frame inputs
│   ├── charts.py            # Plotly Gantt, comparison bars, thrashing curve
│   └── tables.py            # Styled tables, HIT/FAULT coloring, CSV export
├── tests/
│   ├── test_scheduling.py   # Golden CPU values and edge cases
│   ├── test_paging.py       # Golden paging counts, Belady, property tests
│   ├── test_metrics.py      # Metrics, <1s benchmark, architecture & AppTest checks
│   └── test_validators.py   # Valid, boundary, and invalid input cases
├── data/
│   └── sample_inputs.json   # Preset scheduling and paging demo scenarios
├── docs/
│   ├── screenshots/         # README banner and app screenshots
│   ├── algorithms.md        # Pseudocode and tie-breaking specifications
│   └── test_cases.md        # Test case matrix and outcomes
├── pyproject.toml           # pytest configuration
└── requirements.txt         # streamlit, pandas, plotly, pytest
```

---

## Limitations

- Processes model integer CPU bursts only, with no I/O waits, context-switch overhead, or preemptive SJF (SRTF) / preemptive Priority.
- Multilevel queue and multilevel feedback queue schedulers are not included.
- Virtual memory simulation operates on integer page reference sequences rather than OS kernel page tables or physical RAM.
- State lives in the current browser session only; use the Combined Report CSV buttons to export results.

---

<p align="center">
  Built by <strong>Parth Goyal</strong>
</p>
