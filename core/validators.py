"""Input parsing and validation helpers raising ValidationError on bad input."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from typing import Any

from core.models import Process


class ValidationError(ValueError):
    """Raised when user-provided simulation inputs fail validation."""


def _parse_strict_int(value: Any, field_name: str) -> int:
    """Convert value to an integer or raise ValidationError if non-integer."""
    if isinstance(value, bool) or value is None:
        raise ValidationError(f"{field_name} must be an integer.")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if math.isnan(value) or not value.is_integer():
            raise ValidationError(f"{field_name} must be an integer, got {value!r}.")
        return int(value)
    if isinstance(value, str):
        text = value.strip()
        if not text or not re.fullmatch(r"[+-]?\d+", text):
            raise ValidationError(f"{field_name} must be an integer, got {value!r}.")
        return int(text)
    raise ValidationError(f"{field_name} must be an integer, got {value!r}.")


def _coerce_process(item: Process | Mapping[str, Any], index: int) -> Process:
    """Convert a Process or row mapping into a validated Process instance."""
    if isinstance(item, Process):
        pid, arrival, burst, priority = item.pid, item.arrival, item.burst, item.priority
    elif isinstance(item, Mapping):
        pid = item.get("pid", item.get("PID", ""))
        arrival = item.get("arrival", item.get("Arrival", item.get("arrival_time")))
        burst = item.get("burst", item.get("Burst", item.get("burst_time")))
        priority = item.get("priority", item.get("Priority", 0))
    else:
        raise ValidationError(f"Row {index + 1}: invalid process entry.")

    pid_str = "" if pid is None else str(pid).strip()
    if not pid_str:
        raise ValidationError(f"Row {index + 1}: PID cannot be empty.")
    if pid_str.upper() == "IDLE":
        raise ValidationError(f"Row {index + 1}: PID 'IDLE' is reserved.")

    arr_int = _parse_strict_int(arrival, f"Arrival time for {pid_str}")
    burst_int = _parse_strict_int(burst, f"Burst time for {pid_str}")
    prio_int = _parse_strict_int(0 if priority is None else priority, f"Priority for {pid_str}")

    if arr_int < 0:
        raise ValidationError(f"Arrival time for {pid_str} cannot be negative (got {arr_int}).")
    if burst_int <= 0:
        raise ValidationError(f"Burst time for {pid_str} must be positive (got {burst_int}).")

    return Process(pid=pid_str, arrival=arr_int, burst=burst_int, priority=prio_int)


def validate_processes(processes: Sequence[Process | Mapping[str, Any]]) -> list[Process]:
    """Validate a sequence of processes or row dicts and return Process objects."""
    if not processes:
        raise ValidationError("Process list cannot be empty. Add at least one process.")

    validated: list[Process] = []
    seen_pids: set[str] = set()
    for idx, item in enumerate(processes):
        proc = _coerce_process(item, idx)
        if proc.pid in seen_pids:
            raise ValidationError(f"Duplicate PID '{proc.pid}'. Every process must have a unique PID.")
        seen_pids.add(proc.pid)
        validated.append(proc)
    return validated


def validate_quantum(quantum: Any) -> int:
    """Validate that the Round Robin time quantum is an integer >= 1."""
    q_int = _parse_strict_int(quantum, "Time quantum")
    if q_int < 1:
        raise ValidationError(f"Time quantum must be at least 1 (got {q_int}).")
    return q_int


def validate_frames(frames: Any) -> int:
    """Validate that the number of memory frames is an integer >= 1."""
    f_int = _parse_strict_int(frames, "Number of frames")
    if f_int < 1:
        raise ValidationError(f"Number of frames must be at least 1 (got {f_int}).")
    return f_int


def parse_reference_string(raw: str | Sequence[Any]) -> list[int]:
    """Parse a space/comma-separated page reference string into non-negative ints."""
    if isinstance(raw, str):
        tokens = [tok for tok in re.split(r"[\s,]+", raw.strip()) if tok]
    elif isinstance(raw, Sequence):
        tokens = list(raw)
    else:
        raise ValidationError("Page reference string must be text or a list of integers.")

    if not tokens:
        raise ValidationError("Page reference string cannot be empty.")

    pages: list[int] = []
    for idx, tok in enumerate(tokens):
        page = _parse_strict_int(tok, f"Page reference #{idx + 1}")
        if page < 0:
            raise ValidationError(f"Page reference #{idx + 1} cannot be negative (got {page}).")
        pages.append(page)
    return pages
