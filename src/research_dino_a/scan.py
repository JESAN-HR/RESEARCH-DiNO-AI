"""Shared CPU scan pipeline. Results own disjoint targets even with extra context."""
from bisect import bisect_right
from dataclasses import dataclass
from itertools import batched

from .model import Cancelled
from .prose import WORD, blocks, word_count, windows, english_warning
from .scoring import EXCLUDED, Finding, aggregate, classify

MIN_WORDS = 20
SHORT = "Insufficient local evidence (minimum 20 words)"


@dataclass
class Result:
    findings: list[Finding]
    summary: dict
    warning: str = ""


def _runs(eligible):
    run = []
    for block in eligible:
        if run and (block.paragraph != run[-1].paragraph + 1
                    or run[-1].section != block.section or block.start - run[-1].end > 128):
            yield run
            run = []
        run.append(block)
    if run:
        yield run


def _nearby(text, w, run, model):
    """Expand only within the same uninterrupted selection. Retain target offsets."""
    if w.words >= MIN_WORDS:
        return w.tokens, None
    if not w.words:
        return None, None
    # The surrounding prose is a bounded slice, never a skipped paragraph.
    left = list(WORD.finditer(text, max(run[0].start, w.start - 4096), w.start))
    right = list(WORD.finditer(text, w.end, min(run[-1].end, w.end + 4096)))
    need = MIN_WORDS - w.words
    for before in range(min(need, len(left)), -1, -1):
        after = need - before
        if after > len(right):
            continue
        start = left[-before].start() if before else w.start
        end = right[after-1].end() if after else w.end
        fragment = text[start:end]
        if word_count(fragment) >= MIN_WORDS:
            ids = model.encode(fragment)
            if 0 < len(ids) <= model.budget:
                return ids, (start, end)
    return None, None


def scan(text, model, *, parts=None, overrides=None, progress=lambda done, total: None,
         cancelled=lambda: False, batch_size=1, english=True):
    """Only explicit reviewer choices appear in overrides, keyed by paragraph."""
    overrides = overrides or {}
    parts = blocks(text) if parts is None else parts
    items, eligible = [], []
    total = done = 0
    starts = [block.start for block in parts]

    def location(a, b):
        first = parts[bisect_right(starts, a)-1]
        last = parts[bisect_right(starts, b-1)-1]
        return first.range_to(last)

    for block in parts:
        if cancelled():
            raise Cancelled
        count = word_count(text[block.start:block.end])
        use = overrides.get(block.paragraph, not block.reason)
        if use and count:
            eligible.append(block)
            total += count
        else:
            items.append(Finding(block.start, block.end, count, block.location, block.section,
                                 EXCLUDED, reason=("No words" if not count else block.reason or "User selection"),
                                 manual_exclusion=overrides.get(block.paragraph) is False))
    progress(0, total)

    def targets():
        for run in _runs(eligible):
            # A short isolated section can be withheld before tokenization.
            if sum(word_count(text[b.start:b.end]) for b in run) < MIN_WORDS or not english:
                for block in run:
                    n = word_count(text[block.start:block.end])
                    yield (block.start, block.end, n, block.section, None, None,
                           SHORT if english else "English required")
                continue
            for w in windows(text, run, model, cancelled):
                ids, context = _nearby(text, w, run, model)
                a, b = context or (w.start, w.end)
                reason = "" if ids else SHORT
                if ids and english_warning(text[a:b]):
                    ids, context, reason = None, None, "English required"
                yield w.start, w.end, w.words, w.block.section, ids, context, reason

    for group in batched(targets(), batch_size):
        if cancelled():
            raise Cancelled
        inputs = [target[4] for target in group if target[4] is not None]
        scores = model.score(inputs) if inputs else []
        if len(scores) != len(inputs):
            raise ValueError("Incomplete batch.")
        if cancelled():
            raise Cancelled
        values = iter(scores)
        for a, b, n, section, ids, context, reason in group:
            score = next(values) if ids is not None else None
            items.append(Finding(a, b, n, location(a, b), section,
                                 classify(score) if ids is not None else EXCLUDED, score, reason,
                                 context=context, context_location=location(*context) if context else ""))
            done += n
        progress(done, total)
    if total != done:
        raise ValueError("Incomplete coverage. No result available.")
    items.sort(key=lambda x: x.start)
    summary = aggregate(items)
    warning = "Short sample. Interpret cautiously." if 0 < summary["eligible"] < 100 else ""
    return Result(items, summary, warning)
