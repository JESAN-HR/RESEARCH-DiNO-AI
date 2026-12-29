"""Regression fixture supplied in the independent review. No private material."""
import pytest
from pypdf import PdfReader
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from research_dino_a import desktop
from research_dino_a.extract import Document
from research_dino_a.report import export
from research_dino_a.scan import scan
from test_desktop import wait

a = "The students placed two glass trays in the classroom and recorded the amount of water in them every morning before the first class started. "
b = "A separate note should stay outside both scans when the reader leaves this paragraph unchecked."
c = "Morning and afternoon temperatures were recorded separately because the sunlight reached the window only after lunch."
doc = Document(a * 4 + "\f" + c + "\n" + b + "\nResults\nYes.")
OFF, ON = Qt.CheckState.Unchecked, Qt.CheckState.Checked


class Probe:
    budget = 510

    def __init__(self):
        self.saw_note = False
        self.scored = []

    def encode(self, text):
        self.saw_note |= b in text
        return text.split()

    def score(self, batch):
        self.scored.extend(len(ids) for ids in batch)
        return [0.25 for _ in batch]


@pytest.fixture
def reader(monkeypatch):
    app = QApplication.instance() or QApplication([])
    probe = Probe()

    def worker(folder, text, parts, overrides, progress, cancelled):
        return scan(text, probe, parts=parts, overrides=overrides, progress=progress, cancelled=cancelled)

    monkeypatch.setattr(desktop, "validate", lambda path, cancel: path)
    monkeypatch.setattr(desktop, "run_isolated", worker)
    win = desktop.Reader()
    win.resize(860, 650)
    win.show()
    wait(win)
    win.load(doc)
    win.rows.item(2).setCheckState(OFF)
    yield win, probe
    wait(win)
    win.close()
    app.processEvents()


def test_unchanged_analyze_twice(reader):
    win, probe = reader
    results = []
    for _ in range(2):
        win.go.click()
        wait(win)
        assert win.result
        results.append(win.result)
    counts = [(r.summary["eligible"], r.summary["excluded"]) for r in results]
    assert counts[0] == counts[1], counts
    import os
    from pathlib import Path
    if capture := os.environ.get("DINO_REPEAT_PREVIEW"):
        for mode in ("light", "dark"):
            QApplication.processEvents()
            assert win.grab().save(str(Path(capture) / (mode + ".png")))
            win.theme.click()
    assert not probe.saw_note
    assert results[0].findings == results[1].findings
    assert counts == [(112, 17)] * 2
    assert probe.scored == [112, 112]


def test_unchanged_review_twice(reader):
    win, _ = reader
    for _ in range(2):
        win.review_btn.click()
    assert win.rows.item(2).checkState() == OFF


def read_pdf(path):
    pdf = PdfReader(path)
    return " ".join((" ".join(p.extract_text() for p in pdf.pages) + " "
                     + str(pdf.metadata) + " " + str(pdf.outline)).split())


@pytest.mark.parametrize("brief", [False, True])
def test_unchecked_note_private(tmp_path, brief):
    result = scan(doc.text, Probe(), overrides={3: False})
    path = tmp_path / "test.pdf"
    export(path, doc.text, result, brief)
    body = read_pdf(path)
    leaked = b in body or "A separate note" in body
    assert not leaked
    if brief:
        assert "The students" not in body and "Results" not in body and "Morning and" not in body
    else:
        assert "The students" in body

def test_retry_reset_and_revision(reader):
    win, probe = reader
    win.theme.click()
    win.go.click()
    win.cancel.click()
    wait(win)
    assert win.result is None
    win.go.click()
    wait(win)
    assert win.result.summary["excluded"] == 17
    win.filters.setCurrentIndex(2)
    win.theme.click()
    win.review_btn.click()
    assert win.rows.item(2).checkState() == OFF and not probe.saw_note
    win.reset_btn.click()
    assert win.rows.item(2).checkState() == ON
    win.rows.item(2).setCheckState(OFF)
    win.reader.insertPlainText(" ")
    assert not win.choices and win.result is None
    win.load(doc)
    win.rows.item(2).setCheckState(OFF)
    win.load(Document(doc.text))
    assert win.rows.item(2).checkState() == ON
    win.clear_btn.click()
    assert not win.choices and win.doc is None


def test_manual_inclusion_and_locations(reader):
    win, probe = reader
    # Structural table classification, as preserved from DOCX extraction.
    original = Document(doc.text, structural={doc.parts[1].start: "Table cell"})
    win.load(original)
    assert win.rows.item(1).checkState() == OFF
    win.rows.item(1).setCheckState(ON)
    win.rows.item(2).setCheckState(OFF)
    win.rows.setCurrentRow(1)
    assert win.reader.textCursor().selectedText() == c
    for _ in range(2):
        win.review_btn.click()
        assert win.doc is original and win.parts[1].reason == "Table cell"
        assert win.rows.item(1).checkState() == ON
        win.go.click()
        wait(win)
        first, note, heading, tail = win.result.findings
        assert first.location == "pp. 1-2 / paras. 1-2"
        assert (first.start, first.end) == (0, doc.parts[1].end)
        assert note.manual_exclusion and not heading.manual_exclusion
        assert tail.raw is None and "Insufficient local evidence" in tail.reason
        assert tail.location == "p. 2 / para. 5"
        win.rows.setCurrentRow(0)
        highlights = win.reader.extraSelections()
        assert highlights[0].cursor.selectionEnd() == first.end
        assert win.reader.textCursor().selectionEnd() == first.end
        assert win.summary.text().startswith("112 analyzed")
        assert "Gray means excluded" in win.hint.text()
    assert not probe.saw_note


def test_opt_in_does_not_persist(reader, tmp_path, monkeypatch):
    win, _ = reader
    win.go.click()
    wait(win)
    for name, consent in (("explicit", True), ("default", False)):
        path = tmp_path / (name + ".pdf")
        monkeypatch.setattr(win, "pick", lambda _: path)
        assert not win.excerpts.isChecked()
        if consent:
            win.excerpts.click()
        win.pdf.click()
        wait(win)
        body = read_pdf(path)
        assert (b in body) == consent
        assert "Source pp. 1-2 / paras. 1-2" in body
        assert "Report page 1" in body and "Results" in body
        assert "112 analyzed words / 17 excluded words" in body
    assert not win.excerpts.isChecked()
    win.excerpts.click()
    win.summary_only.click()
    assert not win.excerpts.isChecked() and win.excerpts.isHidden()


def test_cli_agrees(tmp_path, monkeypatch, capsys):
    import sys
    import json
    from research_dino_a import __main__ as cli
    from research_dino_a import VERSION
    draft = tmp_path / "fixture.txt"
    draft.write_bytes(doc.text.encode())
    probe = Probe()
    monkeypatch.setattr(cli, "Desklib", lambda *args: probe)
    for brief in (False, True):
        dest = tmp_path / f"sample-{brief}.pdf"
        monkeypatch.setattr(sys, "argv", ["research-dino-a", str(draft), "--exclude-paragraph",
                                         "3", "--pdf", str(dest)] + (["--summary-only"] if brief else []))
        assert cli.main() == 0
        output = json.loads(capsys.readouterr().out)
        assert (output["eligible"], output["excluded"], output["shares"]) == (112, 17, None)
        first, note, heading, tail = output["passages"]
        assert first["location"] == "pp. 1-2 / paras. 1-2"
        assert (first["start"], first["end"]) == (0, doc.parts[1].end)
        assert note["manual_exclusion"] and tail["raw"] is None
        body = read_pdf(dest)
        assert "112 analyzed words / 17 excluded words" in body
        assert VERSION in body and "Calibration unavailable" in body
        assert output["legend"] in body
        leaked = b in body or "separate note" in body
        assert not leaked
        assert ("Results" in body) != brief
    assert not probe.saw_note


def test_private_marker_and_automatic_reason(tmp_path):
    marker = "PRIVATEQX847"
    text = a + "\n" + marker + "\n" + c
    document = Document(text, structural={len(a)+1: "Table cell"})
    for choice in ({}, {2: False}):
        result = scan(text, Probe(), parts=document.parts, overrides=choice)
        note = result.findings[1]
        assert note.reason == "Table cell"
        assert note.manual_exclusion == bool(choice)
        for brief in (True, False):
            path = tmp_path / f"case-{len(choice)}-{brief}.pdf"
            export(path, text, result, brief)
            assert marker not in read_pdf(path)
            assert marker.encode() not in path.read_bytes()


def test_local_context_not_double_counted():
    model = Probe()
    model.budget = 24
    r = scan(a + "\nYes.", model)
    assert r.summary["eligible"] == 25 and r.summary["excluded"] == 0
    assert model.scored == [24, 20]
    tail = r.findings[-1]
    assert tail.words == 1 and tail.context and tail.context[0] < tail.start
    assert tail.context_location == "p. 1 / paras. 1-2"
    model = Probe()
    r = scan(a + "\n" + b + "\nYes.", model, overrides={2: False})
    assert not model.saw_note and model.scored == [24]
    assert r.findings[-1].raw is None and r.findings[-1].context is None

def test_structural_docx_reviewer_override(reader, tmp_path):
    from zipfile import ZipFile
    from research_dino_a.extract import read_document
    win, _ = reader
    path = tmp_path / "body.docx"
    with ZipFile(path, "w") as file:
        file.writestr("word/document.xml", f"""
        <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
        <w:body><w:p><w:r><w:t>{a}</w:t></w:r></w:p>
        <w:tbl><w:tr><w:tc><w:p><w:r><w:t>{b}</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
        </w:body></w:document>""")
    win.load(read_document(path))
    assert win.rows.item(1).checkState() == OFF
    win.rows.item(1).setCheckState(ON)
    for _ in range(2):
        win.go.click()
        wait(win)
        assert win.result.summary["eligible"] == 39
        win.review_btn.click()
        assert win.rows.item(1).checkState() == ON
    win.reset_btn.click()
    assert win.rows.item(1).checkState() == OFF
    assert win.parts[1].reason == "Table cell"


def test_manual_heading_cannot_leak(reader, tmp_path):
    win, _ = reader
    win.rows.item(3).setCheckState(ON)
    win.rows.item(3).setCheckState(OFF)
    win.go.click()
    wait(win)
    assert win.result.findings[2].manual_exclusion
    path = tmp_path / "hidden.pdf"
    export(path, doc.text, win.result)
    assert "Results" not in read_pdf(path)


def test_synced_folder_prompts(reader, tmp_path, monkeypatch):
    win, _ = reader
    folder = tmp_path / "OneDrive - Synthetic"
    folder.mkdir()
    picker = desktop.Picker(win, "Export PDF")
    picker.show_folder(folder)
    warnings = []

    def decline(*args):
        warnings.append(True)
        return desktop.QMessageBox.StandardButton.No

    monkeypatch.setattr(desktop.QMessageBox, "warning", decline)
    picker.choose()
    assert warnings and picker.result() == 0
    assert not list(folder.iterdir())
    picker.close()
