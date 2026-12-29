"""Render only the public synthetic demo in the actual reader. Never load a user path."""
from pathlib import Path
import sys
from time import monotonic, sleep


def capture(folder):
    from PySide6.QtWidgets import QApplication
    from research_dino_a.desktop import Reader
    from research_dino_a.model import ROOT
    from research_dino_a.extract import Document
    demo = (ROOT / "fixtures/demo.txt").read_text("utf-8").strip()
    from PySide6.QtGui import QFontDatabase
    from research_dino_a.prose import word_count
    method = (ROOT / "fixtures/review.txt").read_text("utf-8").split("\n\n")[3]
    text = "Methods\n" + method + "\n\nResults\n" + demo
    app = QApplication.instance() or QApplication([])
    app.setStyle("Fusion")
    if "Georgia" not in QFontDatabase.families() or "Segoe UI" not in QFontDatabase.families():
        raise RuntimeError("Use native Windows Qt with installed UI fonts for guide captures.")
    win = Reader()
    win.resize(1080, 735)
    win.show()

    def wait():
        deadline = monotonic() + 240
        while win.job:
            app.processEvents()
            sleep(.03)
            assert monotonic() < deadline
        app.processEvents()
        win.update_counts()
        app.processEvents()

    def save(name):
        assert win.doc.text == text and win.reader.toPlainText() == text
        assert win.grab().save(str(folder / name))

    wait()
    assert win.ready
    win.load(Document(text))
    wait()
    save("selection.png")
    win.go.click()
    wait()
    assert win.result and win.result.summary["eligible"] == word_count(method) + word_count(demo)
    win.theme.click()
    app.processEvents()
    save("analysis.png")
    win.close()


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    directory.mkdir(parents=True, exist_ok=False)
    capture(directory)
