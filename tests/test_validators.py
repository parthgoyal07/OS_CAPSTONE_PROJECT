"""Tests for input parsing and validation."""

import pytest

from core.models import Process
from core.validators import (
    ValidationError,
    parse_reference_string,
    validate_frames,
    validate_processes,
    validate_quantum,
)


def test_validate_processes_accepts_valid_dicts_and_dataclasses() -> None:
    rows = [
        {"PID": "P1", "Arrival": 0, "Burst": 5, "Priority": 3},
        Process(pid="P2", arrival=1, burst=3, priority=2),
    ]
    result = validate_processes(rows)
    assert result == [
        Process(pid="P1", arrival=0, burst=5, priority=3),
        Process(pid="P2", arrival=1, burst=3, priority=2),
    ]


@pytest.mark.parametrize(
    "rows",
    [
        [],
        [{"pid": "P1", "arrival": 0, "burst": 0, "priority": 1}],
        [{"pid": "P1", "arrival": 0, "burst": -2, "priority": 1}],
        [{"pid": "P1", "arrival": -1, "burst": 4, "priority": 1}],
        [
            {"pid": "P1", "arrival": 0, "burst": 4, "priority": 1},
            {"pid": "P1", "arrival": 1, "burst": 2, "priority": 2},
        ],
        [{"pid": " ", "arrival": 0, "burst": 4, "priority": 1}],
        [{"pid": "IDLE", "arrival": 0, "burst": 4, "priority": 1}],
        [{"pid": "P1", "arrival": 1.5, "burst": 4, "priority": 1}],
        [{"pid": "P1", "arrival": 0, "burst": "abc", "priority": 1}],
    ],
)
def test_validate_processes_rejects_invalid_inputs(rows: list[dict]) -> None:
    with pytest.raises(ValidationError):
        validate_processes(rows)


def test_validate_quantum_valid_and_invalid() -> None:
    assert validate_quantum(1) == 1
    assert validate_quantum("4") == 4
    for bad in (0, -1, 1.5, "abc", True, None):
        with pytest.raises(ValidationError):
            validate_quantum(bad)


def test_validate_frames_valid_and_invalid() -> None:
    assert validate_frames(1) == 1
    assert validate_frames(3) == 3
    for bad in (0, -3, 2.5, "xyz", False, None):
        with pytest.raises(ValidationError):
            validate_frames(bad)


def test_parse_reference_string_supports_spaces_and_commas() -> None:
    assert parse_reference_string("7 0 1 2 0 3") == [7, 0, 1, 2, 0, 3]
    assert parse_reference_string("7, 0,1,  2 , 0") == [7, 0, 1, 2, 0]
    assert parse_reference_string([1, 2, 3]) == [1, 2, 3]


@pytest.mark.parametrize("raw", ["", "   ", "7 a 2", "7 1.5 2", "7 -1 2", []])
def test_parse_reference_string_rejects_invalid(raw: str | list) -> None:
    with pytest.raises(ValidationError):
        parse_reference_string(raw)
