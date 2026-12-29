"""Prepare only a fixed, local paired diagnostic from the public test release."""
import hashlib
import json
from pathlib import Path
import duckdb

folder = Path("data/scidet")
for name, sha in {
    "ai.parquet": "6924cfd729fd0e7ba45c6b4d7b27a7e5bcda1847b12e2ef9568b45a3bf931416",
    "human.parquet": "aa2185b19f2f5f36c82e5301d6419e1626ea3109ffde094c99b07bc0c6f3f3b9",
}.items():
    if hashlib.sha256((folder / name).read_bytes()).hexdigest() != sha:
        raise SystemExit("Check the SciDet-Bench revision and digests.")
db = duckdb.connect(config={"autoinstall_known_extensions": False, "autoload_known_extensions": False})
rows = db.execute("""
    SELECT h.paper_id, h.section_type, h.text, a.text FROM 'data/scidet/human.parquet' h
    JOIN 'data/scidet/ai.parquet' a ON h.id=a.human_id
    WHERE h.label=0 AND a.label=1 AND a.generator='deepseek' AND a.task='notes'
    ORDER BY h.id
""")
papers = set()
with (folder / "pairs.jsonl").open("x", encoding="utf-8") as out:
    for paper, section, original, draft in rows.fetchall():
        if not paper or paper in papers or not all(150 <= len(x.split()) <= 220 for x in (original, draft)):
            continue
        papers.add(paper)
        for label, text in [("human", original), ("notes", draft)]:
            obj = dict(paper=paper, split="test", label=label, section=section, text=text)
            print(json.dumps(obj), file=out)
        if len(papers) == 12:
            break
print(f"Prepared {len(papers)} public test pairs.")
