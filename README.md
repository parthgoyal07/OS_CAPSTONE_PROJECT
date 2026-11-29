# OS Capstone Simulator: CPU Scheduling + Virtual Memory

**Project #19 — Operating Systems Capstone**  
**Author:** Parth Goyal | B.Tech CSE (Data Science), K.R. Mangalam University  
**Stack:** Python 3.10+ · Streamlit · pandas · Plotly · pytest

---

## Table of Contents

- [Objective](#objective)
- [Problem & Solution](#problem--solution)
- [Key Features](#key-features)
- [Architecture & Folder Structure](#architecture--folder-structure)
- [Tech Stack](#tech-stack)
- [Installation & Quick Start](#installation--quick-start)
- [User Guide (4 Interactive Tabs)](#user-guide-4-interactive-tabs)
- [Algorithms, Formulas & Tie-Breaking Rules](#algorithms-formulas--tie-breaking-rules)
- [Golden Examples (Verified Outputs)](#golden-examples-verified-outputs)
- [Input Validation & Error Handling](#input-validation--error-handling)
- [Sample Scenarios & CSV Export](#sample-scenarios--csv-export)
- [Testing & Quality Checks](#testing--quality-checks)
- [Screenshots](#screenshots)
- [Known Limitations & Viva Extensions](#known-limitations--viva-extensions)

---

## Objective

An interactive web application that lets students and evaluators **visualize, compare, and verify** how an operating system schedules processes on the CPU and manages virtual memory pages—combining deterministic simulation engines, Gantt timelines, color-coded frame traces, thrashing sweeps, Belady's anomaly detection, and CSV reporting in one tool.

---

## Problem & Solution

- **The Problem:** CPU scheduling and virtual memory page replacement are usually solved manually on paper one algorithm at a time. Manual calculations are error-prone, algorithms are rarely compared side by side on identical workloads, and behaviors like CPU idle gaps, convoy effects, thrashing, and Belady's anomaly stay abstract.
- **The Solution:** A single Streamlit simulator backed by a pure-Python `core/` engine (`core/` has zero UI dependencies) and a presentation layer (`ui/` + `app.py`). Changing any process row, time quantum, page reference string, or frame count immediately recomputes all algorithms and updates every chart, table, and conclusion.

---

## Key Features

### 1. CPU Scheduling Simulator
- **Editable Process Table:** Add, edit, or remove rows (`PID`, `Arrival`, `Burst`, `Priority`) using `st.data_editor`.
- **Four Scheduling Algorithms:**
  - **FCFS** (First-Come, First-Served)
  - **SJF** (Shortest Job First — non-preemptive)
  - **Priority** (non-preemptive; **lower number = higher priority**)
  - **Round Robin** (configurable integer time quantum `>= 1`)
- **Interactive Plotly Gantt Charts:** Consistent color per `PID` and explicit grey `IDLE` segments whenever the CPU waits for the next arrival.
- **Per-Process & Aggregate Metrics:** `Completion`, `Turnaround`, `Waiting`, and `Response` times for each process, plus `Avg Waiting`, `Avg Turnaround`, `Avg Response`, `CPU Utilization (%)`, and `Throughput`.
- **Side-by-Side Comparison:** Comparison table highlighting the best-performing algorithm for each metric, paired with a grouped Plotly bar chart.

### 2. Virtual Memory Page Replacement Simulator
- **Flexible Reference Input:** Accepts space- or comma-separated non-negative integer page numbers and frame counts (`1–20`).
- **Three Replacement Policies:** **FIFO**, **LRU**, and **Optimal (MIN)**.
- **Color-Coded Step-by-Step Frame Tables:** Each memory access displays frame slots, `HIT` (green) or `FAULT` (red), and the evicted page (if any).
- **Totals & Comparison Chart:** Page faults, page hits, hit ratio, fault ratio, comparison summary table, and grouped Faults vs. Hits bar chart.

### 3. Thrashing & Belady's Anomaly Lab
- **Frame Sweep (`1..N`):** Sweeps frame counts from `1` to `N` (`2–12`) and plots Page Faults vs. Number of Frames for FIFO, LRU, and Optimal.
- **Automatic Belady's Anomaly Detector:** Inspects adjacent frame counts and flags any case where increasing frames increases page faults (e.g., FIFO jumping from `9` faults at `3` frames to `10` faults at `4` frames), with a one-click **Load Belady Example** button.

### 4. Combined Report, Sample Loaders & Export
- **Auto-Generated Conclusions:** Dynamically computes one-line CPU and Memory conclusions from the live simulation results (never hardcoded).
- **Preset Sample Scenarios:** Sidebar buttons powered by `data/sample_inputs.json`.
- **CSV Export:** Downloadable `scheduling_results.csv` and `paging_results.csv`.

---

## Architecture & Folder Structure

The codebase enforces strict separation of concerns:

```text
User Inputs (ui/inputs.py)
        │
        ▼
Validation & Parsing (core/validators.py ──► raises ValidationError)
        │
        ▼
Pure-Python Engines (core/scheduling.py, core/paging.py, core/analysis.py)
        │
        ▼
Metrics & Conclusions (core/metrics.py ──► models in core/models.py)
        │
        ▼
Presentation Layer (ui/charts.py, ui/tables.py, app.py)
```

- **`core/`** contains pure Python + `dataclasses` only—no `streamlit`, `plotly`, or `pandas` imports (verified by automated tests).
- **`ui/` and `app.py`** contain zero algorithm logic; they validate via `core/`, render charts/tables, and catch `ValidationError` to show friendly `st.error(...)` messages.

```text
.
├── app.py                     # Streamlit entry point & 4-tab layout wiring
├── requirements.txt           # streamlit, pandas, plotly, pytest
├── pyproject.toml             # pytest configuration (pythonpath = ["."])
├── .gitignore
├── core/                      # Pure-Python simulation & validation layer
│   ├── __init__.py
│   ├── models.py              # Process, GanttSegment, ProcessMetrics, SchedulingResult,
│   │                          # PageStep, PagingResult, BeladyAnomaly, FrameSweepResult
│   ├── validators.py          # ValidationError, validate_processes, validate_quantum,
│   │                          # validate_frames, parse_reference_string
│   ├── scheduling.py          # run_fcfs, run_sjf, run_priority, run_round_robin, run_all_schedulers
│   ├── paging.py              # run_fifo, run_lru, run_optimal, run_all_paging
│   ├── metrics.py             # Averages, utilization, throughput, comparisons, conclusions
│   └── analysis.py            # sweep_frames, detect_belady_anomalies
├── ui/                        # Streamlit presentation layer
│   ├── __init__.py
│   ├── inputs.py              # Sidebar sample buttons, process editor, quantum/frame inputs
│   ├── charts.py              # Plotly Gantt, comparison bars, and thrashing curve
│   └── tables.py              # Styled comparison & HIT/FAULT tables, CSV exporters
├── tests/                     # Automated pytest suite (41 tests)
│   ├── test_scheduling.py     # Golden CPU results + single process, IDLE gaps, quantum edge cases
│   ├── test_paging.py         # Golden paging counts, Belady's anomaly, random property tests
│   ├── test_metrics.py        # Metrics, dynamic conclusions, <1s benchmark, AppTest UI checks
│   └── test_validators.py     # Normal, boundary, and invalid input validation tests
├── data/
│   └── sample_inputs.json     # Preloaded CPU scheduling and virtual memory demo scenarios
└── docs/
    ├── algorithms.md          # Pseudocode and tie-breaking rules for every algorithm
    ├── test_cases.md          # Normal / boundary / invalid test matrix
    └── screenshots/           # Directory reserved for UI screenshots
```

---

## Tech Stack

| Component | Purpose |
|---|---|
| **Python 3.10+** | Core simulation logic, dataclasses, type hints (tested on Python 3.13) |
| **Streamlit** | Multi-tab interactive web UI, `st.data_editor`, callbacks, CSV downloads |
| **pandas** | Tabular formatting, row/column styling (`HIT`/`FAULT`, best-metric highlights), CSV export |
| **Plotly** | Interactive Gantt timelines, grouped comparison bar charts, thrashing line charts |
| **pytest** | Unit, golden, property-based, performance, and Streamlit `AppTest` verification |

---

## Installation & Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/parthgoyal07/OS_CAPSTONE_PROJECT.git
cd OS_CAPSTONE_PROJECT

# 2. Create and activate a virtual environment
python -m venv .venv

# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

# macOS / Linux:
# source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the Streamlit application
streamlit run app.py
```

Open the local URL printed by Streamlit (typically `http://localhost:8501`).

---

## User Guide (4 Interactive Tabs)

| Tab | What You Can Do |
|---|---|
| **CPU Scheduling** | Edit the process table (`PID`, `Arrival`, `Burst`, `Priority`), adjust the Round Robin time quantum, inspect all 4 Gantt charts (with `IDLE` gaps), review per-process metrics, and compare algorithms in the highlighted table & bar chart. |
| **Page Replacement** | Enter a space/comma-separated page reference string and frame count, inspect color-coded `HIT` (green) / `FAULT` (red) frame tables for FIFO, LRU, and Optimal, and compare fault/hit counts. |
| **Thrashing & Belady** | Adjust max frames (`1..N`), view the faults-vs-frames curve for all 3 algorithms, click **Load Belady Example**, and observe the Belady's anomaly warning callout. |
| **Combined Report** | View auto-generated CPU and Memory conclusions side by side, inspect summary tables, and download `scheduling_results.csv` and `paging_results.csv`. |

---

## Algorithms, Formulas & Tie-Breaking Rules

### CPU Scheduling Formulas (Integer Time Units)
- **Turnaround Time (`TAT`):** `Completion - Arrival`
- **Waiting Time (`WT`):** `TAT - Burst`
- **Response Time (`RT`):** `First CPU Start - Arrival`
- **CPU Utilization (`%`):** `(Busy Time / Total Elapsed Time) * 100`
- **Throughput:** `Number of Processes / Total Elapsed Time`

### Tie-Breaking Conventions
- **FCFS:** Ordered by `arrival` ascending, ties broken by table entry order.
- **SJF (Non-Preemptive):** Among arrived processes (`arrival <= time`), pick smallest `burst`; ties broken by earlier `arrival`, then lexicographical `PID`.
- **Priority (Non-Preemptive):** Lower priority number = higher priority; ties broken by earlier `arrival`, then lexicographical `PID`.
- **Round Robin:** When a new process arrives at the exact instant a quantum expires, the **newly arrived process is enqueued before the pre-empted process is re-queued**.
- **Idle CPU:** When no arrived process is ready, CPU advances to the next arrival and records an `IDLE` segment.

### Page Replacement Rules
- All frames start empty (`None`). Placing a page in an empty frame counts as a **FAULT** with `evicted = None`.
- **FIFO:** Evicts the page loaded earliest.
- **LRU:** Evicts the page whose last reference step is oldest.
- **Optimal:** Evicts the page whose next future reference is farthest away; if multiple resident pages are never referenced again, **evicts the one loaded earliest**.

Full pseudocode is documented in [docs/algorithms.md](docs/algorithms.md).

---

## Golden Examples (Verified Outputs)

### CPU Scheduling Golden Input (`Quantum = 2`)

| PID | Arrival | Burst | Priority |
|---|---|---|---|
| `P1` | 0 | 5 | 3 |
| `P2` | 1 | 3 | 2 |
| `P3` | 2 | 8 | 1 |
| `P4` | 3 | 6 | 4 |

| Algorithm | Execution Order | Avg WT | Avg TAT | Avg RT |
|---|---|---|---|---|
| **FCFS** | `P1(0–5), P2(5–8), P3(8–16), P4(16–22)` | **5.75** | **11.25** | **5.75** |
| **SJF** | `P1(0–5), P2(5–8), P4(8–14), P3(14–22)` | **5.25** | **10.75** | **5.25** |
| **Priority** | `P1(0–5), P3(5–13), P2(13–16), P4(16–22)` | **7.00** | **12.50** | **7.00** |
| **Round Robin (q=2)** | `P1, P2, P3, P1, P4, P2, P3, P1, P4, P3, P4, P3` (`P1=14, P2=11, P3=22, P4=20`) | **9.75** | **15.25** | **2.00** |

### Page Replacement Golden Input (`7 0 1 2 0 3 0 4 2 3`, `frames = 3`)

| Algorithm | Page Faults | Page Hits | Hit Ratio |
|---|---|---|---|
| **FIFO** | **9** | 1 | 10.0% |
| **LRU** | **8** | 2 | 20.0% |
| **Optimal** | **6** | 4 | 40.0% |

### Belady's Anomaly Golden Input (`1 2 3 4 1 2 5 1 2 3 4 5`)

| Frames | FIFO Faults | LRU Faults | Optimal Faults |
|---|---|---|---|
| **3** | **9** | 10 | 7 |
| **4** | **10** (Anomaly!) | 8 | 6 |

FIFO faults strictly increase (`9 -> 10`) when moving from 3 to 4 frames; the app automatically flags this anomaly, while LRU and Optimal remain monotonic.

---

## Input Validation & Error Handling

`core/validators.py` defines a custom `ValidationError` caught cleanly in `app.py` (`st.error(...)`) so invalid inputs never produce a Python stack trace. Rejected inputs include:
- Empty process table
- Empty or whitespace-only `PID`, or reserved `PID` (`"IDLE"`)
- Duplicate `PID`s
- Negative arrival time (`< 0`) or non-positive burst time (`<= 0`)
- Non-integer `Arrival`, `Burst`, `Priority`, `Quantum`, `Frames`, or page tokens (including floats, strings, booleans, `None`/`NaN`)
- Round Robin quantum `< 1` or frame count `< 1`
- Empty page reference string or negative page numbers (`< 0`)

---

## Sample Scenarios & CSV Export

Preset scenarios in [data/sample_inputs.json](data/sample_inputs.json) can be loaded from the sidebar:
- **CPU Scheduling:** `Golden Test Case (Default)`, `CPU Idle Gaps Demo`, `Convoy Effect (FCFS vs SJF)`
- **Virtual Memory:** `Golden Test Case (Default)`, `Belady's Anomaly Classic`, `Thrashing / Working Set Demo`

The **Combined Report** tab exports:
- `scheduling_results.csv` — per-process metrics (`Algorithm`, `PID`, `Arrival`, `Burst`, `Priority`, `Completion`, `Turnaround`, `Waiting`, `Response`) across all 4 schedulers.
- `paging_results.csv` — step-by-step traces (`Algorithm`, `Step`, `Page`, `Frame 1..N`, `Status`, `Evicted`) across all 3 page replacement policies.

---

## Testing & Quality Checks

Run the full automated test suite:

```bash
pytest -v
```

What is verified across the **41 automated tests** (details in [docs/test_cases.md](docs/test_cases.md)):
- **Golden verification:** Exact matches for FCFS, SJF, Priority, Round Robin (`q=2`), FIFO/LRU/Optimal, and Belady's anomaly.
- **Boundary & edge cases:** Single process (`WT = 0`), CPU `IDLE` gaps before first arrival and between processes, `quantum >= max_burst` matching FCFS, `quantum = 1`, `frames = 1`, and `frames >= distinct pages`.
- **Property tests:** Random reference strings asserting `Optimal <= LRU` and `Optimal <= FIFO`.
- **Validation tests:** Comprehensive invalid-input parameterization raising `ValidationError`.
- **Performance & architecture:** Verified `< 1.0s` execution for 50 processes + 200 page references + frame sweep `1..6`, and zero UI library imports inside `core/`.
- **UI integration (`AppTest`):** Verified default golden metrics render cleanly, **Load Belady Example** triggers the Belady warning, and invalid reference input (`"7 a 2"`) surfaces a friendly error without exceptions.

---

## Screenshots

Placeholder section for screenshots captured from `streamlit run app.py` under `docs/screenshots/`:

- `docs/screenshots/01_cpu_scheduling.png` — CPU Scheduling Gantt charts & per-process metrics
- `docs/screenshots/02_cpu_comparison.png` — Side-by-side scheduler comparison table & bar chart
- `docs/screenshots/03_page_replacement.png` — FIFO / LRU / Optimal color-coded frame tables
- `docs/screenshots/04_thrashing_belady.png` — Faults vs. frames sweep & Belady's anomaly alert
- `docs/screenshots/05_combined_report.png` — Combined CPU + Memory report & CSV export
- `docs/screenshots/06_validation_error.png` — Friendly validation error handling

---

## Known Limitations & Viva Extensions

### Out of Scope / Limitations
- **Non-preemptive SJF and Priority only:** Preemptive SRTF and preemptive Priority are not included in the base build.
- **No multilevel queues:** Multilevel queue / feedback queue schedulers are excluded.
- **Simulation only:** Models logical integer time units and page reference sequences rather than OS kernel hardware interrupts or physical RAM.
- **Single-session state:** No database persistence or multi-user saved sessions.

### Common Live Modification Ideas (Viva Prep)
- Add **SRTF** (preemptive SJF) as a new function in `core/scheduling.py`.
- Add a toggle in `run_priority` for higher-number = higher-priority.
- Add **Second-Chance (Clock)** or **MRU** page replacement in `core/paging.py`.
- Add context-switch overhead to `run_round_robin`.
