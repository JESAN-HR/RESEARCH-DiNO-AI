import pytest
from pathlib import Path

from research_dino_a.extract import InputError, read_document
from research_dino_a.model import ModelError, validate
from research_dino_a.storage import local_path


def test_network_paths():
    share = r"\\example.invalid\private\demo.txt"
    with pytest.raises(OSError):
        local_path(share)
    with pytest.raises(ModelError):
        validate(share)
    with pytest.raises(InputError):
        read_document(Path(share))

def test_sync_warning(tmp_path, monkeypatch):
    from research_dino_a.storage import appears_synced
    assert appears_synced(tmp_path / "OneDrive - School" / "report.pdf")
    monkeypatch.setenv("OneDrive", str(tmp_path / "redirected"))
    assert appears_synced(tmp_path / "redirected" / "report.pdf")
    assert not appears_synced(Path("C:/local-test-only/report.pdf"))
