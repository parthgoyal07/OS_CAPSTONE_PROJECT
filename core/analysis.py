"""Frame-sweep thrashing analysis and Belady's anomaly detection."""

from __future__ import annotations

from collections.abc import Sequence

from core.models import BeladyAnomaly, FrameSweepResult
from core.paging import run_fifo, run_lru, run_optimal
from core.validators import parse_reference_string, validate_frames


def detect_belady_anomalies(
    algorithm: str,
    frame_counts: Sequence[int],
    faults: Sequence[int],
) -> list[BeladyAnomaly]:
    """Return any pairs of adjacent frame counts where faults strictly increased."""
    anomalies: list[BeladyAnomaly] = []
    for i in range(1, len(frame_counts)):
        if faults[i] > faults[i - 1]:
            anomalies.append(
                BeladyAnomaly(
                    algorithm=algorithm,
                    frames_before=frame_counts[i - 1],
                    faults_before=faults[i - 1],
                    frames_after=frame_counts[i],
                    faults_after=faults[i],
                )
            )
    return anomalies


def sweep_frames(
    reference_string: str | Sequence[int],
    max_frames: int,
) -> FrameSweepResult:
    """Sweep frames 1..max_frames for FIFO, LRU, Optimal and detect Belady's anomaly."""
    pages = parse_reference_string(reference_string)
    upper = validate_frames(max_frames)
    frame_counts = list(range(1, upper + 1))

    faults_by_algorithm: dict[str, list[int]] = {
        "FIFO": [run_fifo(pages, f).faults for f in frame_counts],
        "LRU": [run_lru(pages, f).faults for f in frame_counts],
        "Optimal": [run_optimal(pages, f).faults for f in frame_counts],
    }

    anomalies: list[BeladyAnomaly] = []
    for algo, fault_series in faults_by_algorithm.items():
        anomalies.extend(detect_belady_anomalies(algo, frame_counts, fault_series))

    return FrameSweepResult(
        frame_counts=frame_counts,
        faults_by_algorithm=faults_by_algorithm,
        belady_anomalies=anomalies,
    )
