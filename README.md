# OS Capstone Simulator: CPU Scheduling + Virtual Memory

**Project #19 — Operating Systems Capstone**
**Author:** Parth Goyal | B.Tech CSE (Data Science), K.R. Mangalam University

---

## Objective

An interactive Streamlit simulator that visualizes how an operating system schedules processes on the CPU and manages pages in virtual memory, enabling side-by-side comparison of classic algorithms with deterministic metrics, Gantt charts, step-by-step frame tables, thrashing curves, and Belady's anomaly detection.

---

## Features

- **CPU Scheduling Simulator**
  - Editable process table (`PID`, `Arrival`, `Burst`, `Priority`) with add/edit/delete support.
  - **FCFS**, **SJF (Non-Preemptive)**, **Priority (Non-Preemptive, lower number = higher priority)**, and **Round Robin** (configurable time quantum).
  - Interactive Plotly **Gantt charts** showing explicit `IDLE` CPU gaps.
  - Per-process `Completion`, `Turnaround`, `Waiting`, and `Response` times plus averages, CPU utilization %, and throughput.
  - Side-by-side comparison table (highlighting the best algorithm per metric) and grouped bar chart.
- **Virtual Memory Page Replacement Simulator**
  - Space- or comma-separated page reference string and configurable frame count.
  - **FIFO**, **LRU**, and **Optimal (MIN)** algorithms.
  - Step-by-step frame tables color-coded green for `HIT` and red for `FAULT`, with evicted page tracking.
  - Totals for page faults, hits, hit ratio, fault ratio, and comparison bar chart.
- **Thrashing & Belady's Anomaly Lab**
  - Sweeps frame counts `1..N` and plots page faults vs. frames across FIFO, LRU, and Optimal.
  - Automatically flags **Belady's anomaly** whenever increasing frames increases FIFO faults, with a one-click classic demo loader.
- **Combined Report & Export**
  - Side-by-side CPU and Memory summaries with auto-generated conclusions computed from live results.
  - One-click **Sample Scenario** loaders in the sidebar (`data/sample_inputs.json`).
  - **CSV Export** for both scheduling results and paging traces.

---

## Tech Stack

- **Python 3.10+**
- **Streamlit** (UI presentation)
- **pandas** (dataframes & styled tables)
- **Plotly** (Gantt charts, bar charts, thrashing line plots)
- **pytest** (unit, golden, property, and validation tests)

---

## Setup & Run

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the Streamlit app
streamlit run app.py
```

---

## Running Tests

```bash
pytest -v
```

## Algorithms Overview

- **FCFS (First-Come, First-Served):** Non-preemptive; executes processes in arrival order (tie-breaker: table entry order).
- **SJF (Shortest Job First):** Non-preemptive; picks the arrived process with the smallest burst time (tie-breakers: arrival time, then PID).
- **Priority (Non-Preemptive):** Picks the arrived process with the lowest priority number (tie-breakers: arrival time, then PID).
- **Round Robin:** Preemptive time-sliced queue; processes arriving when a slice expires are enqueued before the pre-empted process is re-queued.
- **FIFO / LRU / Optimal Paging:** Empty frames fill first; FIFO evicts the oldest loaded page, LRU evicts the least recently used page, and Optimal evicts the page used farthest in the future (tie-breaker: earliest loaded).

See [docs/algorithms.md](docs/algorithms.md) for full pseudocode and [docs/test_cases.md](docs/test_cases.md) for the test matrix.

---

## Screenshots

Placeholder for application screenshots (to be captured after running `streamlit run app.py` and saved under `docs/screenshots/`):

- `docs/screenshots/01_cpu_scheduling.png` — CPU Scheduling Gantt charts & per-process metrics
- `docs/screenshots/02_cpu_comparison.png` — Side-by-side scheduler comparison table & bar chart
- `docs/screenshots/03_page_replacement.png` — FIFO / LRU / Optimal color-coded frame tables
- `docs/screenshots/04_thrashing_belady.png` — Faults vs. frames sweep & Belady's anomaly alert
- `docs/screenshots/05_combined_report.png` — Combined CPU + Memory report & CSV export
- `docs/screenshots/06_validation_error.png` — Friendly validation error handling

---

## Known Limitations

- **Non-preemptive SJF and Priority only:** Preemptive SRTF and preemptive Priority are out of scope.
- **No multilevel queues:** Multilevel queue / multilevel feedback queue schedulers are not included.
- **Simulation only:** Models logical time units and integer page references rather than real OS kernel hardware interrupts or physical RAM.
- **Single-session state:** No database persistence or multi-user saved sessions.
