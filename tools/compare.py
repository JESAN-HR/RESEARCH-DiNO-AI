"""Research-only paired comparison. Never called by the reader."""
import hashlib
import json
from pathlib import Path
import re
from time import perf_counter
import unicodedata

from research_dino_a.model import Desklib

# Independently expressed mapping following nakas/GPTTrace v5e normalize.py.
# Reference and attribution in docs/MODELS.md. Operate on complete passages.
SOURCE = "аеорсухіјѕһԁԛԝӏАВЕКМНОРСТХІЈЅҮԀԚԜΑΒΕΖΗΙΚΜΝΟΡΤΥΧονικρτυχα"
LOOK = str.maketrans(SOURCE, "aeopcyxijshdqwlABEKMHOPCTXIJSYDQWABEZHIKMNOPTYXovikptuxa")
FOREIGN = re.compile(r"[\u0370-\u052f]")


def normalize(text):
    filtered = "".join(c for c in text if unicodedata.category(c) != "Cf"
                       and not 0xFE00 <= ord(c) <= 0xFE0F)
    kept = sum(c.isascii() and c.isalpha() for c in filtered)
    if kept <= len(FOREIGN.findall(filtered.translate(LOOK))):
        return filtered

    def substitute(word):
        mapped = word[0].translate(LOOK)
        return word[0] if FOREIGN.search(mapped) else mapped
    return re.sub(r"[^\W\d_]+", substitute, filtered)


class Candidate:
    def __init__(self, key, spec):
        from tokenizers import Tokenizer
        import onnxruntime as ort
        self.key = key
        folder = Path("models") / key
        for name, digest in spec["files"].items():
            with (folder / name).open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != digest:
                    raise ValueError("Candidate integrity failure.")
        self.tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        self.tokenizer.no_truncation()
        self.tokenizer.no_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.log_severity_level = 3
        graph = next(name for name in spec["files"] if name.endswith(".onnx"))
        self.session = ort.InferenceSession((folder / graph).read_bytes(), options,
                                             providers=["CPUExecutionProvider"])
        self.session.disable_fallback()
        self.budget = spec["max_tokens"]

    def encode(self, text):
        return self.tokenizer.encode(normalize(text) if self.key == "ettin" else text).ids

    def score(self, batch):
        import numpy as np
        ids = np.array(batch, dtype=np.int64)
        feeds = {}
        for entry in self.session.get_inputs():
            assert entry.name in ("input_ids", "attention_mask")
            feeds[entry.name] = np.ones_like(ids) if "mask" in entry.name else ids
        logits = self.session.run(None, feeds)[0].astype(np.float64)
        assert logits.shape == (len(batch), 2) and np.isfinite(logits).all()
        probs = np.exp(logits - logits.max(axis=1, keepdims=True))
        return (probs[:, 1] / probs.sum(axis=1)).tolist()


def compare():
    spec = json.loads(Path(__file__).with_name("candidates.json").read_text("utf-8"))
    models = {"desklib": Desklib(threads=2)}
    models.update({key: Candidate(key, entry) for key, entry in spec.items()})
    with Path("data/scidet/pairs.jsonl").open(encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh]
    assert len(rows) == 24 and len({row["paper"] for row in rows}) == 12
    stats = {name: dict(higher=0, ties=0, seconds=0.) for name in models}
    skipped = 0
    for idx in range(0, len(rows), 2):
        pair = rows[idx:idx+2]
        assert pair[0]["paper"] == pair[1]["paper"]
        assert [r["label"] for r in pair] == ["human", "notes"]
        encoded = {key: [model.encode(r["text"]) for r in pair] for key, model in models.items()}
        if any(not 0 < len(ids) <= models[key].budget for key in models for ids in encoded[key]):
            skipped += 1
            continue
        for key, model in models.items():
            start = perf_counter()
            human, draft = [model.score([ids])[0] for ids in encoded[key]]
            assert all(0 <= x <= 1 for x in (human, draft))
            stats[key]["seconds"] += perf_counter() - start
            stats[key]["higher"] += int(draft > human)
            stats[key]["ties"] += int(draft == human)
    print(json.dumps(dict(valid_pairs=12-skipped, over_budget=skipped, exploratory=stats), indent=2))


if __name__ == "__main__":
    compare()
