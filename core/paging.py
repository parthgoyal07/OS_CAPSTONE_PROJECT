"""Virtual memory page replacement algorithms: FIFO, LRU, and Optimal."""

from __future__ import annotations

from collections.abc import Sequence

from core.metrics import build_paging_result
from core.models import PageStep, PagingResult
from core.validators import parse_reference_string, validate_frames


def _find_optimal_victim(
    slots: list[int | None],
    pages: list[int],
    current_idx: int,
    loaded_at: dict[int, int],
) -> int:
    """Return slot index of page used farthest in future (ties: earliest loaded)."""
    future = pages[current_idx + 1 :]
    best_slot = 0
    best_key = (-1, 0)
    for slot_idx, page in enumerate(slots):
        assert page is not None
        next_use = future.index(page) if page in future else float("inf")
        candidate_key = (next_use, -loaded_at[page])
        if candidate_key > best_key:
            best_key = candidate_key
            best_slot = slot_idx
    return best_slot


def _simulate_paging(
    algorithm: str,
    reference_string: str | Sequence[int],
    num_frames: int,
) -> PagingResult:
    """Execute FIFO, LRU, or Optimal page replacement and record every step."""
    pages = parse_reference_string(reference_string)
    capacity = validate_frames(num_frames)
    slots: list[int | None] = [None] * capacity
    loaded_at: dict[int, int] = {}
    last_used: dict[int, int] = {}
    steps: list[PageStep] = []

    for idx, page in enumerate(pages):
        if page in slots:
            last_used[page] = idx
            steps.append(PageStep(idx + 1, page, list(slots), hit=True, evicted=None))
            continue

        evicted: int | None = None
        if None in slots:
            target_slot = slots.index(None)
        elif algorithm == "FIFO":
            target_slot = min(range(capacity), key=lambda s: loaded_at[slots[s]])  # type: ignore[index]
        elif algorithm == "LRU":
            target_slot = min(range(capacity), key=lambda s: last_used[slots[s]])  # type: ignore[index]
        else:
            target_slot = _find_optimal_victim(slots, pages, idx, loaded_at)

        if slots[target_slot] is not None:
            evicted = slots[target_slot]
            assert evicted is not None
            loaded_at.pop(evicted, None)
            last_used.pop(evicted, None)

        slots[target_slot] = page
        loaded_at[page] = idx
        last_used[page] = idx
        steps.append(PageStep(idx + 1, page, list(slots), hit=False, evicted=evicted))

    return build_paging_result(algorithm, steps)


def run_fifo(reference_string: str | Sequence[int], num_frames: int) -> PagingResult:
    """Run First-In First-Out page replacement simulation."""
    return _simulate_paging("FIFO", reference_string, num_frames)


def run_lru(reference_string: str | Sequence[int], num_frames: int) -> PagingResult:
    """Run Least Recently Used page replacement simulation."""
    return _simulate_paging("LRU", reference_string, num_frames)


def run_optimal(reference_string: str | Sequence[int], num_frames: int) -> PagingResult:
    """Run Optimal (Belady's MIN) page replacement simulation."""
    return _simulate_paging("Optimal", reference_string, num_frames)


def run_all_paging(
    reference_string: str | Sequence[int],
    num_frames: int,
) -> list[PagingResult]:
    """Run FIFO, LRU, and Optimal on the same reference string and frame count."""
    return [
        run_fifo(reference_string, num_frames),
        run_lru(reference_string, num_frames),
        run_optimal(reference_string, num_frames),
    ]
