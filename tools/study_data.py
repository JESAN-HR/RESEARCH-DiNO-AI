"""Prepare research groups in memory. No HTTP and no manuscript-derived logs."""
from collections import Counter
import hashlib
import html
import json
from pathlib import Path
import re
import tempfile

from research_dino_a.storage import local_path, appears_synced

ROOT = Path(__file__).resolve().parents[1]
CACHE = local_path(Path(tempfile.gettempdir()) / "research-dino-study-v02").resolve()
if appears_synced(CACHE / "plos.json"):
    raise ValueError("Choose unsynced research storage.")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked(path, sha):
    if digest(path.read_bytes()) != sha:
        raise ValueError("Public source revision mismatch.")
    return path


def plos_groups(*, unused=False):
    response = checked(CACHE / "plos.json", "2d1c741e040d30e662fa0ca42b83415b0190d0f335c48dc467a65c573327b3c6")
    papers = json.loads(response.read_bytes())["resultList"]["result"]
    seen, rows = set(), []
    skips = Counter()
    for record in sorted(papers, key=lambda r: digest(r.get("doi", "").encode())):
        doi = record.get("doi", "")
        abstract = html.unescape(re.sub("<[^>]+>", " ", record.get("abstractText", "")))
        abstract = " ".join(abstract.split())
        pmc = record.get("pmcid", "")
        if (record.get("license") != "cc by" or record.get("language") != "eng"
                or record.get("source") != "MED" or record.get("pubYear") != "2015"
                or not doi.startswith("10.1371/journal.pone.") or not re.fullmatch(r"PMC\d+", pmc)
                or not 80 <= len(abstract.split()) <= 220):
            skips["metadata_or_length"] += 1
            continue
        authors = set()
        for author in record.get("authorList", {}).get("author", []):
            if name := author.get("fullName"):
                authors.add(re.sub(r"\W+", "", name.casefold()))
            if identifier := author.get("authorId", {}).get("value"):
                authors.add(identifier.casefold())
        if not authors or seen.intersection(authors):
            skips["author"] += 1
            continue
        seen.update(authors)
        index = len(rows)
        split = ("development" if index < 8 else "calibration" if index < 108 else "test")
        rows.append(dict(paper=doi, authors=sorted(authors), family=pmc, section="abstract",
                         split=split, label="human", language="en", text=abstract, unit="abstract"))
    if len(rows) < 151:
        raise ValueError(f"Insufficient PLOS groups ({len(rows)}).")
    if unused:
        return rows[151:]
    return rows[:148], rows[148:151], skips


def paper_id(value):
    return re.sub(r"v\d+$", "", str(value).strip().casefold())


def scidet_groups():
    import duckdb
    folder = ROOT / "data" / "scidet"
    tables = [checked(folder / f"{key}.parquet", sha) for key, sha in (
        ("human", "aa2185b19f2f5f36c82e5301d6419e1626ea3109ffde094c99b07bc0c6f3f3b9"),
        ("ai", "6924cfd729fd0e7ba45c6b4d7b27a7e5bcda1847b12e2ef9568b45a3bf931416"))]
    inspected = [json.loads(line) for line in (folder / "pairs.jsonl").read_text("utf-8").splitlines()]
    excluded = {paper_id(row["paper"]) for row in inspected}
    if len(excluded) != 12 or len(inspected) != 24:
        raise ValueError("Prior study inventory missing.")
    db = duckdb.connect(config={"autoinstall_known_extensions": False, "autoload_known_extensions": False})
    records = db.execute("""
        SELECT h.id, h.paper_id, h.section_type, h.text, a.task, a.text
        FROM read_parquet(?) h JOIN read_parquet(?) a ON h.id=a.human_id
        WHERE h.label=0 AND a.label=1 AND ((a.generator='deepseek' AND a.task='notes')
              OR (a.generator='qwen' AND a.task='topic')) ORDER BY h.id
    """, [str(p) for p in tables]).fetchall()
    db.close()
    candidates = {}
    for original, paper, section, source, task, draft in records:
        group = paper_id(paper)
        if paper and group not in excluded:
            candidates.setdefault(group, {}).setdefault(task, (original, section, source, draft))
    pairs, mixed = [], []
    for group in sorted(candidates, key=lambda g: digest(g.encode())):
        index = len(pairs)//2 + len(mixed)
        task = ("notes", "topic")[index % 2]
        if task not in candidates[group]:
            continue
        original, section, source, draft = candidates[group][task]
        base = dict(paper=group, family=original, section=section, split="test", language="en")
        label = "notes" if task == "notes" else "generated"
        if index < 40:
            pairs.extend([dict(**base, label=l, text=t, unit="passage")
                          for l, t in (("human", source), (label, draft))])
        else:
            gap = "\nResults\n"
            mixed.append(dict(**base, text=source+gap+draft, label="mixed", unit="constructed",
                              spans=[[0, len(source), "human"],
                                     [len(source)+len(gap), len(source+gap+draft), label]]))
        if index == 43:
            break
    if len(pairs) != 80 or len(mixed) != 4:
        raise ValueError("Insufficient held-out groups.")
    return pairs, mixed, inspected


def article(row):
    from defusedxml import ElementTree
    path = CACHE / (row["family"] + ".xml")
    if not path.exists():
        return None
    root = ElementTree.fromstring(path.read_bytes())
    if row["paper"] != root.findtext(".//article-id[@pub-id-type='doi']") or root.find("body") is None:
        raise ValueError("Mismatched article.")
    lines = ["Abstract", row["text"]]
    def visit(element):
        for child in element:
            if child.tag == "sec":
                visit(child)
            elif child.tag in ("title", "p"):
                line = " ".join("".join(child.itertext()).split())
                lines.append(("# " if child.tag == "title" else "") + line)
    visit(root.find("body"))
    references = root.findall(".//back/ref-list/ref")
    if references:
        lines += ["References", *(" ".join("".join(r.itertext()).split()) for r in references)]
    return dict(row, text="\n".join(lines), section="body", unit="article")


if __name__ == "__main__":
    controls, documents, skips = plos_groups()
    pairs, mixed, old = scidet_groups()
    print("PLOS", Counter(r["split"] for r in controls), "additional articles", len(documents), skips)
    print("SciDet", len(pairs)//2, "mixed", len(mixed), "prior rows excluded", len(old))
