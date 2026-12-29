import pytest

from research_dino_a.model import Cancelled, ModelError
from research_dino_a.worker import run_isolated


def test_isolated_missing_keeps_text(tmp_path):
    with pytest.raises(ModelError, match="Model unavailable"):
        run_isolated(tmp_path, "synthetic", [], {}, lambda *_: None, lambda: False)


def test_cancel_before_launch(tmp_path):
    with pytest.raises(Cancelled):
        run_isolated(tmp_path, "", [], {}, lambda *_: None, lambda: True)


def test_cancel_in_worker(tmp_path):
    checks = iter([False, True])
    with pytest.raises(Cancelled):
        run_isolated(tmp_path, "", [], {}, lambda *_: None, lambda: next(checks))
