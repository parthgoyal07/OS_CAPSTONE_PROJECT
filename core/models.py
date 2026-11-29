"""Dataclasses representing processes, scheduling outputs, and paging outputs."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Process:
    """Represents a CPU process submitted to the scheduler."""

    pid: str
    arrival: int
    burst: int
    priority: int = 0


@dataclass(frozen=True)
class GanttSegment:
    """Represents a contiguous CPU execution or IDLE interval."""

    pid: str
    start: int
    end: int

    @property
    def duration(self) -> int:
        """Return the length of this execution segment."""
        return self.end - self.start


@dataclass(frozen=True)
class ProcessMetrics:
    """Computed scheduling timings for a single completed process."""

    pid: str
    arrival: int
    burst: int
    priority: int
    completion: int
    turnaround: int
    waiting: int
    response: int


@dataclass(frozen=True)
class SchedulingResult:
    """Complete output of a CPU scheduling simulation run."""

    algorithm: str
    gantt: list[GanttSegment]
    process_metrics: list[ProcessMetrics]
    avg_waiting: float
    avg_turnaround: float
    avg_response: float
    cpu_utilization: float
    throughput: float


@dataclass(frozen=True)
class PageStep:
    """Single memory-access step produced by a page replacement simulation."""

    step: int
    page: int
    frames: list[int | None]
    hit: bool
    evicted: int | None = None


@dataclass(frozen=True)
class PagingResult:
    """Complete output of a page replacement simulation run."""

    algorithm: str
    steps: list[PageStep]
    faults: int
    hits: int
    hit_ratio: float
    fault_ratio: float


@dataclass(frozen=True)
class BeladyAnomaly:
    """Describes an observed increase in page faults when frames increase."""

    algorithm: str
    frames_before: int
    faults_before: int
    frames_after: int
    faults_after: int


@dataclass(frozen=True)
class FrameSweepResult:
    """Aggregated fault counts across frame counts 1..max_frames."""

    frame_counts: list[int]
    faults_by_algorithm: dict[str, list[int]]
    belady_anomalies: list[BeladyAnomaly]
