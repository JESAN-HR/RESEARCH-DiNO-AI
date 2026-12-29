"""Arithmetic on unique evidence spans. There is no deployed calibration."""
from collections import Counter
from dataclasses import dataclass
import math

FLAG, UNCERTAIN, CLEAR, EXCLUDED, RAW = "Flagged", "Uncertain", "Unflagged", "Excluded", "Experimental"


@dataclass(frozen=True, slots=True)
class Finding:
    start: int
    end: int
    words: int
    location: str
    section: int
    status: str
    raw: float | None = None
    reason: str = ""
    manual_exclusion: bool = False
    context: tuple[int, int] | None = None
    context_location: str = ""


LEGEND = "Amber means analyzed. Gray means excluded. Neither establishes authorship."


def aggregate(items, complete=True):
    counts = Counter()
    prev = None
    for item in sorted(items, key=lambda f: (f.start, f.end)):
        if item == prev:
            continue
        if prev and item.start < prev.end:
            raise ValueError("Evidence must have disjoint target spans.")
        if item.words < 0 or item.status not in (FLAG, UNCERTAIN, CLEAR, EXCLUDED, RAW):
            raise ValueError("Invalid evidence.")
        counts[item.status] += item.words
        prev = item
    n = counts.total() - counts[EXCLUDED]
    result = {"complete": complete, "eligible": n, "excluded": counts[EXCLUDED],
              "flagged": None, "shares": None}
    if not complete:
        message = "Incomplete scan"
    elif not n:
        message = "Insufficient analyzable prose"
    elif counts[RAW]:
        message = "Flagged share unavailable. No validated calibration."
    else:
        shares = {key: 100 * counts[key] / n for key in (FLAG, UNCERTAIN, CLEAR)}
        result.update(flagged=counts[FLAG], shares=shares)
        message = (f"Flagged {counts[FLAG]} of {n} words ({shares[FLAG]:g}%). "
                   f"Uncertain {shares[UNCERTAIN]:g}%. Unflagged {shares[CLEAR]:g}%.")
    return dict(result, message=message)


def classify(score):
    if not math.isfinite(score) or not 0 <= score <= 1:
        raise ValueError("Invalid model output.")
    return RAW
