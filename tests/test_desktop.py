import os
from pathlib import Path
from time import monotonic, sleep

import pytest
from PySide6.QtWidgets import QApplication

from research_dino_a.desktop import Reader
from research_dino_a.model import DEFAULT

pytestmark = pytest.mark.desktop


def wait(window):
    deadline = monotonic() + 180
    while window.job is not None:
        QApplication.processEvents()
        sleep(.03)
        assert monotonic() < deadline
    QApplication.processEvents()


def test_missing_gui(tmp_path):
    app = QApplication.instance() or QApplication([])
    win = Reader(tmp_path)
    win.show()
    wait(win)
    assert "Model unavailable" in win.model_label.text()
    win.reader.setPlainText("First paragraph\nReferences\nAdditional example")
    win.preview()
    win.rows.setCurrentRow(1)
    assert win.reader.textCursor().selectedText() == "References"
    assert not win.go.isEnabled()
    win.clear()
    assert not win.reader.toPlainText()
    win.close()


@pytest.mark.real
@pytest.mark.skipif(not DEFAULT.exists(), reason="No local academic pack")
def test_full_reader(tmp_path, monkeypatch, disconnected, caplog, capsys):
    app = QApplication.instance() or QApplication([])
    app.setStyle("Fusion")
    win = Reader()
    win.resize(860, 650)
    win.show()
    wait(win)
    assert win.ready
    capture = os.environ.get("DINO_SYNTHETIC_PREVIEW")
    target = Path(capture) if capture else tmp_path
    target.mkdir(exist_ok=True, parents=True)
    demo = (DEFAULT.parents[1] / "fixtures/demo.txt").read_text("utf-8")
    marker = "DINO_PRIVATE_TEST_8621"
    # Capture only the fixed, public synthetic example. Privacy runs use no screenshots.
    text = "Introduction\n" + demo + "\nMethods\n" + demo + "\nResults\n" + demo
    if not capture:
        text += "\n" + marker
    text += "\nReferences\nSynthetic list for reader testing."
    win.reader.setPlainText(text)
    win.review_btn.click()
    assert win.rows.count() == len(win.parts)
    win.go.click()
    win.cancel.click()
    wait(win)
    assert win.result is None
    win.go.click()
    wait(win)
    assert win.result is not None, win.status.text()
    assert win.result.summary["eligible"] == 273 + (4 if not capture else 0)
    assert len(win.reader.extraSelections()) == len(win.result.findings)
    assert len([f for f in win.result.findings if f.raw is not None]) == 3
    if capture:
        assert win.grab().save(str(target / "reader.png"))
    win.theme.click()
    win.filters.setCurrentIndex(1)
    assert win.rows.item(0).isHidden()
    win.rows.setCurrentRow(1)
    assert win.reader.textCursor().hasSelection()
    if capture:
        assert win.grab().save(str(target / "dark.png"))
        monkeypatch.setattr(win, "pick", lambda _: target / "real-demo.pdf")
        win.pdf.click()
        wait(win)
        assert win.status.text() == "PDF saved locally."
    win.clear_btn.click()
    assert not win.reader.toPlainText()
    assert win.job is win.doc is win.result is None
    assert not win.parts and not win.rows.count() and not win.reader.extraSelections()
    win.close()
    assert not disconnected
    captured = capsys.readouterr()
    assert marker not in caplog.text + captured.out + captured.err
    for path in tmp_path.rglob("*"):
        if path.is_file():
            assert marker.encode() not in path.read_bytes()
