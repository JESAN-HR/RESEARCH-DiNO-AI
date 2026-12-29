"""Run with the v0.2.0 portable python.exe. Synthetic review fixture only."""
import os
from pathlib import Path
import socket
import sys
import tempfile
import time


def main():
    base = Path(sys.executable).parent.parent
    assert sys.flags.isolated and all(Path(p).is_relative_to(base) for p in sys.path)
    attempts = []

    def deny(*args, **kwargs):
        attempts.append(1)
        raise AssertionError("Network disabled")

    socket.socket.connect = socket.socket.connect_ex = socket.socket.sendto = deny
    socket.getaddrinfo = socket.create_connection = socket.gethostbyname = deny
    for name in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN", "HF_TOKEN_PATH", "HF_HUB_CACHE",
                 "TRANSFORMERS_CACHE", "HUGGINGFACE_HUB_CACHE"):
        os.environ.pop(name, None)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(HF_HOME=tmp, TORCH_HOME=tmp)
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QApplication
        from pypdf import PdfReader
        from research_dino_a import VERSION
        from research_dino_a.desktop import Reader
        from research_dino_a.extract import Document

        a = "The students placed two glass trays in the classroom and recorded the amount of water in them every morning before the first class started. "
        b = "A separate note should stay outside both scans when the reader leaves this paragraph unchecked."
        c = "Morning and afternoon temperatures were recorded separately because the sunlight reached the window only after lunch."
        doc = Document(a * 4 + "\f" + c + "\n" + b + "\nResults\nYes.")
        app = QApplication([])
        app.setStyle("Fusion")
        win = Reader()
        win.resize(945, 700)
        win.show()

        def wait():
            end = time.monotonic() + 240
            while win.job is not None:
                app.processEvents()
                time.sleep(.03)
                assert time.monotonic() < end
            app.processEvents()

        wait()
        assert win.ready
        win.load(doc)
        win.rows.item(2).setCheckState(Qt.CheckState.Unchecked)
        for _ in range(2):
            win.review_btn.click()
            assert win.rows.item(2).checkState() == Qt.CheckState.Unchecked
        results = []
        for number in (1, 2):
            win.go.click()
            wait()
            result = win.result
            assert result is not None, win.status.text()
            results.append(result)
            assert (result.summary["eligible"], result.summary["excluded"]) == (112, 17)
            assert result.summary["shares"] is None
            body, note, header, tail = result.findings
            assert (body.start, body.end) == (0, doc.parts[1].end)
            assert body.location == "pp. 1-2 / paras. 1-2" and not body.context
            assert note.manual_exclusion and note.raw is header.raw is tail.raw is None
            assert body.raw is not None and "Insufficient" in tail.reason
            print(f"v{VERSION} pass {number}: 112 analyzed / 17 excluded. {body.location}. "
                  f"Target [{body.start},{body.end}). One CPU response, tail withheld.", flush=True)
            win.filters.setCurrentIndex(1)
            win.theme.click()
        assert results[0] == results[1]
        out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tmp)
        out.mkdir(parents=True, exist_ok=True)
        for brief in (False, True):
            path = out / ("summary.pdf" if brief else "full.pdf")
            assert not path.exists()
            win.pick = lambda _: path
            win.summary_only.setChecked(brief)
            win.pdf.click()
            wait()
            pdf = PdfReader(path)
            content = " ".join((" ".join(p.extract_text() for p in pdf.pages)
                                + str(pdf.outline) + str(pdf.metadata)).split())
            assert b not in content and "separate note" not in content
            assert ("The students" in content) != brief
            assert ("Results" in content) != brief
            assert "112 analyzed words / 17 excluded words" in content
        win.clear_btn.click()
        assert not win.choices and not win.doc and not win.result and not win.job
        win.close()
        assert not attempts
        print("Equal results. Both PDFs verified. Cleared. Zero intercepted Python network attempts.")


if __name__ == "__main__":
    main()
