# Test Cases

All automated cases live under `tests/` and run with `pytest -v`.

| ID | Category | Test Case | Input Summary | Expected Result | Status |
|---|---|---|---|---|---|
| T01 | Normal | Golden FCFS | P1(0,5,3), P2(1,3,2), P3(2,8,1), P4(3,6,4) | Avg WT 5.75, Avg TAT 11.25, Avg RT 5.75 | Pass |
| T02 | Normal | Golden SJF | Same 4 processes | Avg WT 5.25, Avg TAT 10.75, Avg RT 5.25 | Pass |
| T03 | Normal | Golden Priority | Same 4 processes (lower=higher) | Avg WT 7.00, Avg TAT 12.50, Avg RT 7.00 | Pass |
| T04 | Normal | Golden Round Robin (q=2) | Same 4 processes, quantum=2 | Completion P1=14, P2=11, P3=22, P4=20; Avg WT 9.75 | Pass |
| T05 | Normal | Golden Paging (FIFO/LRU/Opt) | `7 0 1 2 0 3 0 4 2 3`, frames=3 | Faults: FIFO 9, LRU 8, Optimal 6 | Pass |
| T06 | Normal | Belady's Anomaly Detection | `1 2 3 4 1 2 5 1 2 3 4 5`, frames 1..5 | FIFO rises 9 -> 10 (3 -> 4 frames); flagged | Pass |
| T07 | Boundary | Single process | P1(0,7,1) | WT = 0.0, RT = 0.0 across all 4 schedulers | Pass |
| T08 | Boundary | Idle gap before first arrival | P1(4,6,1) | IDLE segment (0, 4), CPU util 60% | Pass |
| T09 | Boundary | Idle gap between processes | P1(0,2,1), P2(5,5,1) | IDLE segment (2, 5), CPU util 70% | Pass |
| T10 | Boundary | Quantum >= max burst | Golden processes, quantum=50 | RR matches FCFS Gantt and averages | Pass |
| T11 | Boundary | Quantum = 1 | P1(0,3,1), P2(0,2,1), q=1 | 5 unit-length Gantt segments | Pass |
| T12 | Boundary | Frames = 1 | `[1, 1, 2, 2, 3, 1]`, frames=1 | 4 faults, 2 hits | Pass |
| T13 | Boundary | Frames >= distinct pages | `[4, 2, 4, 7, 2, 9, 7]`, frames=4 | 4 faults, 0 evictions | Pass |
| T14 | Property | Optimal lower bound | 15 random strings x 4 frame counts | `Optimal <= LRU` and `Optimal <= FIFO` | Pass |
| T15 | Invalid | Empty process list | `[]` | `ValidationError` raised | Pass |
| T16 | Invalid | Zero or negative burst | Burst = 0 or -2 | `ValidationError` raised | Pass |
| T17 | Invalid | Negative arrival | Arrival = -1 | `ValidationError` raised | Pass |
| T18 | Invalid | Duplicate PIDs | Two rows with PID `P1` | `ValidationError` raised | Pass |
| T19 | Invalid | Empty or reserved PID | `" "` or `"IDLE"` | `ValidationError` raised | Pass |
| T20 | Invalid | Non-integer arrival/burst | `1.5` or `"abc"` | `ValidationError` raised | Pass |
| T21 | Invalid | Invalid quantum | `0`, `-1`, `1.5`, `"abc"`, `True`, `None` | `ValidationError` raised | Pass |
| T22 | Invalid | Invalid frames | `0`, `-3`, `2.5`, `"xyz"`, `False`, `None` | `ValidationError` raised | Pass |
| T23 | Invalid | Invalid reference string | Empty, `"7 a 2"`, `"7 1.5 2"`, `"7 -1 2"` | `ValidationError` raised | Pass |
| T24 | Integration | Dynamic Combined Conclusions | Change inputs and re-evaluate | Conclusions update to match new winners | Pass |
| T25 | Non-Func | Performance benchmark | 50 processes + 200 page refs + sweep 1..6 | Completes in < 1.0 second | Pass |
| T26 | Architecture | Clean layer separation | Scan all files in `core/` | Zero `streamlit`, `plotly`, or `pandas` imports | Pass |
