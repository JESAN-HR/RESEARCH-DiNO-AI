import json

import pytest

from tools.compare import normalize
from tools.evaluate import evaluate, Example, score_data, threshold


def test_ties_and_grouped_metrics():
    cal = [Example(str(i), "human", "other", .3, False) for i in range(100)]
    assert threshold(cal, .01) == .3
    samples = [Example(f"test{i}", label, "other", score, False)
               for i in range(5) for label, score in (("human", .3), ("grammar", .7), ("generated", .8))]
    out = evaluate({"calibration": cal, "test": samples}, .2)
    for key in ("0.01", "0.05"):
        assert out[key]["assistance"]["tp"] == 10
        assert out[key]["generation"]["tp"] == 5
        assert out[key]["generation"]["fp"] == 5
        assert out[key]["generation"]["human_fpr"] == 0
        assert out[key]["generation"]["paper_bootstrap_95"]["recall"] == [1, 1]


def test_group_leakage(tmp_path):
    path = tmp_path / "test.jsonl"
    path.write_text("\n".join(json.dumps(dict(paper=k, family="family", label="human", split=k,
                                              text="sample")) for k in ("calibration", "test")))
    with pytest.raises(ValueError, match="leakage"):
        score_data(path, None)


def test_mapping():
    assert normalize("A рap\u200ber and α test.") == "A paper and a test."
    assert normalize("Ελληνικά") == "Ελληνικά"

def test_duplicate_guards():
    from tools.pipeline import audit
    words = " ".join(f"token{i}" for i in range(125))
    base = dict(paper="A", label="human", split="calibration", text=words, authors=["A1"])
    second = dict(base, paper="B", authors=["B1"], split="test")
    with pytest.raises(ValueError, match="Exact"):
        audit([base, dict(second, text=words.upper())])
    with pytest.raises(ValueError, match="Near"):
        audit([base, dict(second, text=words + " slightly edited")])
    with pytest.raises(ValueError, match="leakage"):
        audit([base, dict(second, authors=["B1", "A1"], text="Different")])
    with pytest.raises(ValueError, match="leakage"):
        audit([base, dict(second, paper="A", text="Different")])


def test_shared_pipeline_long_mixed_and_language():
    from tools.pipeline import collect
    from test_repeat import Probe, a, b
    from research_dino_a.prose import word_count
    from research_dino_a.scan import scan
    source = a * 45
    boundary = "\nResults\n"
    mixed = source + boundary + a
    records = [
        dict(text=mixed, paper="A", unit="constructed", label="mixed",
             spans=[[0, len(source), "human"], [len(source+boundary), len(mixed), "generated"]]),
        dict(text=b, paper="B", label="grammar"),
        dict(text=a, paper="C", label="professional", language="fr"),
        dict(text=a, paper="D", label="mixed", spans=[]),
    ]
    examples, coverage = collect(records, Probe())
    assert len(examples) == 4
    assert sum(e.words for e in examples) == scan(mixed, Probe()).summary["eligible"] == word_count(a)*46
    assert examples[-1].label == "generated"
    assert coverage["no_evidence_inputs"] == 3
    assert coverage["omitted_words"]["mixed_or_ambiguous"] == word_count(a)
    assert coverage["omitted_words"]["English required"] == word_count(a)
    assert coverage["omitted_words"]["Heading"] == 1
    assert 0 < coverage["unscored_word_fraction"] < 1


def test_document_risk_and_cutoffs():
    from tools.study_report import document_rates, wilson
    samples = [Example(str(i), "human", "body", score, False, document=i,
                       unit="article", human_document=True)
               for i, score in enumerate([.4, .7, .9])]
    result = document_rates(samples + [samples[-1]], .7)
    assert result["any_false_flag"] == 1 and result["rate"] == 1/3
    assert result["wilson_95"][0] < 1/3 < result["wilson_95"][1]
    assert wilson(0, 40)[1] > .05
    assert document_rates([], .5)["rate"] is None
