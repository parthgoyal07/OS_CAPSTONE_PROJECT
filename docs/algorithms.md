# Algorithms & Tie-Breaking Rules

This document specifies the exact scheduling and virtual memory page replacement rules implemented in `core/`. All times are integer units and all algorithms are strictly deterministic.

---

## 1. CPU Scheduling Rules

### Metric Definitions
For every process:
- **Turnaround Time (TAT):** `Completion - Arrival`
- **Waiting Time (WT):** `TAT - Burst`
- **Response Time (RT):** `First CPU Start - Arrival`
- **CPU Utilization (%):** `(Busy Time / Total Elapsed Time) * 100`
- **Throughput:** `Number of Processes / Total Elapsed Time`

Whenever no arrived process is ready to run, the CPU advances to the next arrival time and records an `IDLE` segment on the Gantt chart.

### FCFS (First-Come, First-Served)
- **Rule:** Non-preemptive; select the arrived process with the smallest arrival time.
- **Tie-breaker:** Order of entry in the process table.
- **Pseudocode:**
  ```text
  sort processes by (arrival, entry_index)
  time = 0
  for each process p:
      if time < p.arrival:
          emit IDLE(time, p.arrival)
          time = p.arrival
      emit p(time, time + p.burst)
      time += p.burst
  ```

### SJF (Shortest Job First — Non-Preemptive)
- **Rule:** Among all processes with `arrival <= time`, pick the one with the smallest burst time.
- **Tie-breaker:** Earlier `arrival`, then lexicographical `pid`.
- **Pseudocode:**
  ```text
  while pending or ready:
      move all processes with arrival <= time to ready
      if ready is empty:
          emit IDLE(time, next_arrival); time = next_arrival; continue
      pick p in ready minimizing (p.burst, p.arrival, p.pid)
      run p to completion; time += p.burst
  ```

### Priority (Non-Preemptive)
- **Rule:** Lower priority number means higher priority. Among arrived processes, pick the smallest `priority`.
- **Tie-breaker:** Earlier `arrival`, then lexicographical `pid`.
- **Pseudocode:**
  ```text
  while pending or ready:
      move all processes with arrival <= time to ready
      if ready is empty:
          emit IDLE(time, next_arrival); time = next_arrival; continue
      pick p in ready minimizing (p.priority, p.arrival, p.pid)
      run p to completion; time += p.burst
  ```

### Round Robin
- **Rule:** Preemptive circular queue with time quantum `q >= 1`.
- **Tie-breaker:** Processes arriving at the exact instant a quantum expires are enqueued **before** the pre-empted process is re-queued.
- **Pseudocode:**
  ```text
  enqueue arrivals with arrival <= time
  while queue or pending:
      if queue is empty:
          emit IDLE(time, next_arrival); time = next_arrival
          enqueue arrivals <= time; continue
      p = queue.popleft()
      slice = min(q, remaining[p])
      emit p(time, time + slice)
      time += slice; remaining[p] -= slice
      enqueue new arrivals with arrival <= time
      if remaining[p] > 0:
          queue.append(p)
  ```

---

## 2. Virtual Memory Page Replacement Rules

All frames start empty. Loading a page into an empty frame is a **FAULT** with `evicted = None`. Accessing a page already in a frame is a **HIT**.

### FIFO (First-In, First-Out)
- **Rule:** Evict the page that was loaded into memory earliest (`min loaded_at`).
- **Note:** Subject to Belady's anomaly (more frames can yield more faults).

### LRU (Least Recently Used)
- **Rule:** Evict the page whose most recent reference timestamp (`last_used`) is oldest.
- **Note:** Stack algorithm; never exhibits Belady's anomaly.

### Optimal (Belady's MIN)
- **Rule:** Evict the page whose next future reference is farthest away.
- **Tie-breaker:** If multiple resident pages are never referenced again, evict the one loaded earliest (`min loaded_at`).
- **Note:** Theoretical lower bound on page faults; never exhibits Belady's anomaly.
