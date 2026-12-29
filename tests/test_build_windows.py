import os
import shutil
import pytest

from tools import build_windows as win


def test_packaging_integrity(tmp_path):
    root = tmp_path / "portable test"
    root.mkdir()
    file = root / "sample.bin"
    file.write_bytes(b"before")
    records = win.inventory(root)
    assert list(records) == ["sample.bin"]
    win.manifest(records, tmp_path / "SHA256SUMS")
    with pytest.raises(FileExistsError):
        win.manifest(records, tmp_path / "SHA256SUMS")
    file.write_bytes(b"after!")
    assert win.inventory(root) != records
    with pytest.raises(RuntimeError):
        win.require(False, "Insufficient build space")


@pytest.mark.skipif(os.getenv("DINO_COMPILER_TEST") != "1", reason="Explicit local compiler integration")
def test_setup_extraction_only(tmp_path):
    root = tmp_path / "Synthetic package with spaces"
    root.mkdir()
    win.launcher(tmp_path)
    shutil.copy2(tmp_path / win.EXE, root / win.EXE)
    for filename in ("models/desklib/model.safetensors", "help/index.html", "help/RESEARCH-DiNO-A-User-Manual.pdf"):
        f = root / filename
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"Packaging test only")
    records = win.inventory(root)
    # Exercise full-size disk arithmetic without building a multi-GB test fixture.
    records[win.EXE] = (2_600_000_000, records[win.EXE][1])
    result = win.installer(tmp_path, root, tmp_path / "output", records)
    assert result["temporary_extraction_verified"] and not result["installed"]
    with pytest.raises(RuntimeError):
        win.installer(tmp_path, root, tmp_path / "output", win.inventory(root))
    # A substituted payload disagrees with the pre-compile model digest.
    (root / "models/desklib/model.safetensors").write_bytes(b"damaged")
    with pytest.raises(RuntimeError, match="self-check"):
        win.installer(tmp_path, root, tmp_path / "negative", records)
    assert not (tmp_path / "negative/payload-verified.ok").exists()
