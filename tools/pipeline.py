"""Research-only grouping and held-out inference. Never imported by the desktop."""
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
import hashlib
import re
import tempfile
import unicodedata

from research_dino_a.extract import read_document
from research_dino_a.prose import word_count
from research_dino_a.scan import scan
from research_dino_a.storage import appears_synced

NEGATIVE = {"human", "professional"}
ASSISTED = {"grammar", "revision", "notes", "generated"}
GENERATED = {"notes", "generated"}
SECTIONS = {"abstract", "introduction", "methods", "results", "discussion",
            "conclusion", "appendix", "body", "related_work", "theory", "other"}


@dataclass(frozen=True)
class Example:
    paper: str
    label: str
    section: str
    score: float
    short: bool
    words: int = 0
    document: int = 0
    unit: str = "passage"
    language: str = "unknown"
    human_document: bool = False


@dataclass
class Coverage:
    totals: Counter = field(default_factory=Counter)
    omitted: Counter = field(default_factory=Counter)

    def report(self):
        total = self.totals["words"]
        return dict(**self.totals, omitted_words=dict(self.omitted),
                    unscored_word_fraction=sum(self.omitted.values())/total if total else None)


def fingerprints(text):
    tokens = re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold())
    exact = hashlib.sha256(" ".join(tokens).encode()).digest()
    return exact, {tuple(tokens[i:i+5]) for i in range(len(tokens)-4)}


def audit(rows):
    """Enforce grouping and lexical separation before handing any text to a model."""
    seen, prior, comparisons = {}, [], 0
    for row in rows:
        split = row["split"]
        if split not in ("development", "calibration", "test", "inspected"):
            raise ValueError("Invalid split.")
        if not isinstance(row["paper"], str) or not row["paper"] or not row["text"].strip():
            raise ValueError("Missing paper or prose.")
        if row["label"] not in NEGATIVE | ASSISTED | {"mixed"}:
            raise ValueError("Unknown label.")
        for field_name in ("paper", "author", "authors", "family"):
            group = row.get(field_name)
            for identifier in (group if isinstance(group, list) else [group]):
                if identifier:
                    key = (field_name.rstrip("s"), str(identifier).casefold().strip())
                    if seen.setdefault(key, split) != split:
                        raise ValueError("Group leakage.")
        exact, shingles = fingerprints(row["text"])
        for other, sha, candidate in prior:
            if split == other:
                continue
            comparisons += 1
            if exact == sha:
                raise ValueError("Exact duplicate across splits.")
            smaller = min(len(candidate), len(shingles))
            if smaller:
                common = len(candidate & shingles)
                if (common / (len(candidate)+len(shingles)-common) >= .80
                        or (smaller >= 30 and common / smaller >= .90)):
                    raise ValueError("Near duplicate across splits.")
        prior.append((split, exact, shingles))
    return dict(records=len(rows), cross_split_comparisons=comparisons,
                exact_conflicts=0, near_conflicts=0, group_conflicts=0)


def labeled_span(row, finding):
    if row["label"] != "mixed":
        return row["label"]
    start, end = finding.context or (finding.start, finding.end)
    matches = [label for a, b, label in row.get("spans", []) if a <= start and b >= end]
    if len(matches) == 1 and matches[0] in NEGATIVE | ASSISTED:
        return matches[0]
    return None


def collect(rows, detector, directory=None, verbose=False):
    """Run the normal TXT reader on public research inputs only. Summarize omissions."""
    examples, coverage = [], Coverage()
    totals = coverage.totals
    with tempfile.TemporaryDirectory(dir=directory) as temp:
        path = Path(temp) / "input.txt"
        if appears_synced(path):
            raise ValueError("Use an unsynced temporary directory.")
        for i, row in enumerate(rows):
            if verbose and i % 20 == 0:
                print(f"Processing {i+1} of {len(rows)} public inputs", flush=True)
            path.write_bytes(row["text"].encode("utf-8"))
            try:
                doc = read_document(path)
            finally:
                path.unlink(missing_ok=True)
            if row["label"] == "mixed":
                last = 0
                for start, end, label in row.get("spans", []):
                    if not last <= start < end <= len(doc.text) or label not in NEGATIVE | ASSISTED:
                        raise ValueError("Invalid span labels.")
                    last = end
            language = row.get("language", "en")
            section = row.get("section")
            unit = row.get("unit")
            unit = unit if unit in ("article", "abstract", "constructed", "passage") else "passage"
            output = scan(doc.text, detector, parts=doc.parts, english=language == "en")
            totals["inputs"] += 1
            totals["words"] += word_count(doc.text)
            totals["model_passages"] += sum(f.raw is not None for f in output.findings)
            start_index = len(examples)
            for item in output.findings:
                label = labeled_span(row, item)
                if item.raw is None or not label:
                    coverage.omitted[item.reason if item.raw is None else "mixed_or_ambiguous"] += item.words
                    continue
                totals["evaluated_words"] += item.words
                examples.append(Example(row["paper"], label, section if section in SECTIONS else "other",
                                        item.raw, item.words < 100, item.words, i, unit, "en",
                                        row["label"] == "human"))
            if len(examples) == start_index:
                totals["no_evidence_inputs"] += 1
    if totals["words"] != totals["evaluated_words"] + sum(coverage.omitted.values()):
        raise ValueError("Coverage mismatch.")
    return examples, coverage.report()
