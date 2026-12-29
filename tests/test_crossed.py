import pytest
from tools.crossed import ranking, stats, breakdown
from tools.pipeline import Example


def ex(paper, label, score, document=0):
    return Example(paper, label, "body", score, False, 95, document)


def test_order_and_tied_blocks():
    control = ex("a","human",.6)
    positive = ex("a","notes",.6)
    assert ranking([control, positive]) == ranking([positive, control]) == dict(auroc=.5, auprc=.5)
    assert ranking([control]) == dict(auroc=None, auprc=None)
    correct = ex("b","generated",.8)
    assert ranking([control,correct]) == dict(auroc=1, auprc=1)
    m = stats([control, positive, correct], .6)
    assert m["accuracy"] == pytest.approx(2/3)
    assert m["fnr"] == .5 and m["balanced_accuracy"] == .75


def test_one_vote_per_scored_control_and_missing_cells():
    test = [dict(condition="human",discipline="math"),dict(condition="qwen/notes",discipline="math")]
    rows = [ex("a","human",.8), ex("a","human",.7), ex("a","notes",.1,1)]
    result = breakdown(test, rows, .5)
    assert result["human_papers_flagged"] == result["human_papers"] == 1
    assert result["complete_groups"] == 0
    assert result["groups"]["qwen/notes"]["recall"] == 0
