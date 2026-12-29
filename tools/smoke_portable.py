"""Run with dist/research-dino-a/runtime/python.exe, outside the venv."""
from pathlib import Path
import os
import socket
import sys
import tempfile
import time


def stage(number):
    # Optional diagnostic emits fixed numeric stages only.
    if os.environ.get("DINO_SMOKE_STAGE") == "1":
        with Path("tmp/stages.txt").open("a", encoding="ascii") as stream:
            print(number, file=stream)


def smoke():
    stage(1)
    base = Path(sys.executable).parent.parent
    assert sys.flags.isolated and all(Path(p).is_relative_to(base) for p in sys.path)
    attempts = []

    def denied(*args, **kwargs):
        attempts.append(1)
        raise AssertionError("Outbound operation")

    socket.socket.connect = socket.socket.connect_ex = socket.socket.sendto = denied
    socket.getaddrinfo = socket.create_connection = socket.gethostbyname = denied
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN", "HF_TOKEN_PATH", "TRANSFORMERS_CACHE",
                     "HF_HUB_CACHE", "HUGGINGFACE_HUB_CACHE"):
            os.environ.pop(name, None)
        os.environ.update(HF_HOME=tmp, TORCH_HOME=tmp)
        from PySide6.QtWidgets import QApplication
        from research_dino_a.desktop import Reader
        from research_dino_a.extract import read_document
        from research_dino_a.prose import word_count

        stage(2)
        app = QApplication([])
        window = Reader()
        window.show()

        def wait():
            deadline = time.monotonic() + 240
            while window.job is not None:
                app.processEvents()
                time.sleep(.03)
                assert time.monotonic() < deadline
            app.processEvents()

        wait()
        stage(3)
        assert window.ready
        path = Path(__file__).resolve().parents[1] / "fixtures/demo.txt"
        draft = ("\n".join([path.read_text("utf-8")] * 6)).strip()
        # Long enough to exceed a single academic token window.
        window.reader.setPlainText(draft)
        window.review_btn.click()
        window.go.click()
        wait()
        stage(4)
        result = window.result
        assert result and result.summary["eligible"] == word_count(draft) == 546
        assert result.findings[0].start == 0 and result.findings[-1].end == len(draft)
        assert len(result.findings) > 1
        assert all(0 <= f.raw <= 1 for f in result.findings)
        assert result.summary["shares"] is None
        output = Path(tmp) / "synthetic.pdf"
        window.pick = lambda _: output
        window.pdf.click()
        wait()
        stage(5)
        assert output.exists()
        assert "546 analyzed" in read_document(output).text
        stage(6)
        window.clear_btn.click()
        assert not window.doc and not window.job and not window.result
        assert window.reader.document().isEmpty()
        window.close()
        stage(7)
        assert not attempts
        if sys.stdout:
            print("Portable CPU reader OK. 546 words,", len(result.findings),
                  "passages, PDF reopened, session cleared, 0 Python network attempts.")


if __name__ == "__main__":
    smoke()
    stage(8)
