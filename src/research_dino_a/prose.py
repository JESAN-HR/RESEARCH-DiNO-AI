"""Source indices are Python character offsets in the extraction preview."""
from collections import Counter
from dataclasses import dataclass
import re
from itertools import chain
import unicodedata

from .model import Cancelled

WORD = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*")
LINES = re.compile(r"[^\n\r\f]+")
END = re.compile(r"""(?<![.!?])[.!?]++["'’”)]*(?=\s|$)""")
HEADINGS = {"abstract", "introduction", "methods", "materials and methods",
            "results", "discussion", "conclusion", "conclusions", "appendix", "background"}


@dataclass(frozen=True, slots=True)
class Block:
    start: int
    end: int
    page: int
    paragraph: int
    section: int
    reason: str = ""

    @property
    def location(self):
        return self.range_to(self)

    def range_to(self, last):
        pages = f"p. {self.page}" if self.page == last.page else f"pp. {self.page}-{last.page}"
        paragraphs = (f"para. {self.paragraph}" if self.paragraph == last.paragraph
                      else f"paras. {self.paragraph}-{last.paragraph}")
        return f"{pages} / {paragraphs}"


def word_count(text):
    return sum(1 for _ in WORD.finditer(text))


def _table_lines(text):
    """Require row structure, not the number of mathematical delimiters."""
    marked = set()
    previous = None
    for line in LINES.finditer(text):
        value = line.group().strip()
        separator = "\t" if "\t" in value else "|"
        if separator not in value:
            previous = None
            continue
        framed = separator == "|" and value.startswith("|") and value.endswith("|")
        cells = value.strip("|").split(separator) if separator == "|" else value.split(separator)
        rule = len(cells) >= 2 and all(re.fullmatch(r"\s*:?-{3,}:?\s*", c) for c in cells)
        # Unframed pipes must separate fields. Embedded bars, norms and
        # conditional expressions in running prose do not establish rows.
        compact = all(c.strip() and word_count(c) <= 5 for c in cells)
        prose = separator == "|" and any(c in value for c in "(){}=∑‖")
        shaped = len(cells) >= 2 and (rule or (compact and not prose))
        framed_row = framed and len(cells) >= 2 and (
            value.startswith("| ") and value.endswith(" |") or compact and not prose
            and all(c.strip() not in ("and", "or", "with") for c in cells))
        if framed_row or rule or (shaped and len(cells) >= 3 and
                                  (separator == "\t" or " | " in value)):
            marked.add(line.start())
        if previous:
            prev, delim, width, strong, short = previous
            adjacent = text[prev.end():line.start()] in ("\r", "\n", "\r\n")
            if adjacent and delim == separator and width == len(cells) and (
                    rule or strong or (short and shaped and separator == "\t")):
                marked.update((prev.start(), line.start()))
                rule = True
        previous = line, separator, len(cells), rule, shaped
    return marked


def blocks(text, structural=None):
    """One nonblank extracted line per selectable unit."""
    structural = structural or {}
    tables = _table_lines(text)
    tops = Counter()
    if "\f" in text:
        for part in text.split("\f"):
            first = next((s.strip() for s in part.splitlines() if s.strip()), "")
            if len(first) <= 90:
                tops[first] += 1
    result = []
    previous = page = section = 0
    refs = code = False
    for match in LINES.finditer(text):
        content = match.group().strip()
        if not content:
            continue
        breaks = text.count("\f", previous, match.start())
        top = not result or breaks
        page += breaks
        previous = match.end()
        heading = content.casefold().strip("# :.")
        reason = structural.get(match.start(), "")
        if content.startswith("```"):
            code = not code
            reason = "Code fence"
        elif code or content.startswith(("def ", "import ", "class ", "#include ")):
            reason = "Possible code"
        elif top and tops[content] >= 2:
            reason = "Repeated header"
        elif heading in {"references", "bibliography", "works cited"}:
            refs = True
            section += 1
            reason = "References heading"
        elif heading in HEADINGS or content.startswith("# "):
            refs = False
            section += 1
            reason = "Heading"
        elif refs:
            reason = "References"
        elif reason:
            pass  # Structural DOCX evidence takes precedence over text heuristics.
        elif match.start() in tables:
            reason = "Possible table"
        elif "=" in content and word_count(content) < 12 and re.search(r"[+*/^∑√]", content):
            reason = "Possible equation"
        result.append(Block(match.start(), match.end(), page + 1, len(result)+1, section, reason))
    return result


def english_warning(text):
    # Only reject clear script mismatches. Latin script alone cannot identify English.
    letters = [c for c in text[:10000] if c.isalpha()]
    return not letters or sum("LATIN" in unicodedata.name(c, "") for c in letters) < len(letters)*0.6


@dataclass(slots=True)
class Window:
    start: int
    end: int
    words: int
    block: Block
    tokens: list[int]


def split_sentence(text, start, end, model, cancelled):
    """Never encode an unbounded input. Split oversized units preferably at spaces."""
    # Own each word in the span containing its first character, even when
    # a single hyphenated word must be split over several windows.
    starts = (m.start() for m in WORD.finditer(text, start, end))
    next_start = next(starts, end)
    while start < end:
        if cancelled():
            raise Cancelled
        stop = min(end, start + 4096)
        ids = model.encode(text[start:stop])
        if len(ids) > model.budget or stop < end:
            lo, hi = start + 1, stop
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if len(model.encode(text[start:mid])) <= model.budget:
                    lo = mid
                else:
                    hi = mid - 1
            cut = max(text.rfind(" ", start, lo), text.rfind("\t", start, lo))
            stop = cut + 1 if cut > start else lo
            ids = model.encode(text[start:stop])
        words = 0
        while next_start < stop:
            words += 1
            next_start = next(starts, end)
        if len(ids) > model.budget or (words and not ids):
            raise ValueError("Could not encode all words safely.")
        if ids:
            yield start, stop, words, ids
        start = stop


def windows(text, selected, model, cancelled):
    pending = None
    last = None
    for block in selected:
        if cancelled():
            raise Cancelled
        if pending and (last.paragraph+1 != block.paragraph or last.section != block.section
                        or block.start - pending.end > 128):
            yield pending
            pending = None
        last = block
        pos = block.start
        ends = (m.end() for m in END.finditer(text, pos, block.end))
        for end in chain(ends, (block.end,)):
            for a, b, words, ids in split_sentence(text, pos, end, model, cancelled):
                if pending:
                    if b - pending.start <= 8192:
                        combined = model.encode(text[pending.start:b])
                        if len(combined) <= model.budget:
                            pending.end = b
                            pending.tokens = combined
                            pending.words += words
                            continue
                    yield pending
                pending = Window(a, b, words, block, ids)
            pos = end
    if pending:
        yield pending
