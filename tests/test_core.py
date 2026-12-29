import pytest
from research_dino_a.extract import read_document, InputError
from research_dino_a.model import Cancelled
from research_dino_a.prose import blocks, word_count, windows
from research_dino_a.scan import scan
from research_dino_a.scoring import Finding, FLAG, CLEAR, UNCERTAIN, EXCLUDED, aggregate


class Fake:
    budget = 384  # Character tokens must fit at least 20 ordinary words.

    def encode(self, text):
        return list(text)

    def score(self, batch):
        assert all(0 < len(x) <= self.budget for x in batch)
        return [0.123 for _ in batch]


def test_acceptance():
    rows, a = [], 0
    for status, words in [(FLAG, 180), (UNCERTAIN, 120), (CLEAR, 700), (EXCLUDED, 200)]:
        rows.append(Finding(a, a + words, words, "test", 1, status))
        a += words
    s = aggregate(rows * 3)
    assert s["eligible"] == 1000 and s["flagged"] == 180 and s["excluded"] == 200
    assert s["shares"] == {FLAG: 18, UNCERTAIN: 12, CLEAR: 70}
    assert aggregate(rows, False)["shares"] is None
    with pytest.raises(ValueError):
        aggregate(rows + [Finding(10, 20, 10, "test", 1, FLAG)])


@pytest.mark.parametrize("text", ["A repeated sentence. " * 400, "This trial used " * 20000,
                                  "Élodie’s work. 🌱 " * 24 + "z"*10000 + " end.",
                                  "The plots were small.\nThe plots changed.\f" * 20], ids=["repeat","long","unicode","page"])
def test_coverage(text):
    parts = blocks(text)
    progress = []
    result = scan(text, Fake(), parts=parts, overrides={p.paragraph: True for p in parts},
                  progress=lambda n, t: progress.append(n))
    assert result.summary["eligible"] + result.summary["excluded"] == word_count(text) == progress[-1]
    assert result.summary["shares"] is None and progress == sorted(progress)
    assert result.findings[0].start == 0
    assert not text[result.findings[-1].end:].strip()
    assert "".join("".join(text[f.start:f.end].split()) for f in result.findings) == "".join(text.split())


def test_structural():
    text = "Header\nMethods\n" + "This is prose. "*12 + "\fHeader\nReferences\nA reference."
    parts = blocks(text)
    assert parts[0].reason == parts[3].reason == "Repeated header"
    assert parts[-1].page == 2
    assert parts[1].reason == "Heading"
    assert scan(text, Fake()).summary["excluded"] == 6
    # Deliberately included but isolated by an unchecked heading.
    item = scan(text, Fake(), overrides={6: True}).findings[-1]
    assert item.raw is None and "Insufficient" in item.reason


@pytest.mark.parametrize("text", ["", "References\nNo prose.", "Too brief.", "বাংলা লেখা " * 35])
def test_insufficient(text):
    result = scan(text, Fake())
    assert result.summary["message"] == "Insufficient analyzable prose"
    assert result.summary["shares"] is None


def test_cancel_and_bad_score():
    with pytest.raises(Cancelled):
        scan("Word " * 50, Fake(), cancelled=lambda: True)
    bad = Fake()
    bad.score = lambda batch: [float("nan")]
    with pytest.raises(ValueError):
        scan("Word " * 50, bad)


def test_txt(tmp_path):
    path = tmp_path / "test.txt"
    path.write_bytes("Café\r\nxy".encode("utf-8-sig"))
    assert read_document(path).text == "Café\r\nxy"
    path.write_bytes(b"\xff")
    with pytest.raises(InputError):
        read_document(path)
