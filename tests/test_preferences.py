import os
from pathlib import Path

import pytest
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QCheckBox, QComboBox, QSpinBox, QTextBrowser
from research_dino_a.desktop import Reader
from test_desktop import wait

pytestmark = pytest.mark.desktop


def test_accessible_settings_counts_and_clear(tmp_path):
    app = QApplication.instance() or QApplication([])
    # Windows Qt's offscreen plugin can start with no font database and render
    # every character as a wide box. Load the actual system UI font in-process.
    if os.name == "nt" and app.platformName() == "offscreen" and not QFontDatabase.families():
        font = Path(os.environ["WINDIR"]) / "Fonts/segoeui.ttf"
        assert QFontDatabase.addApplicationFont(str(font)) >= 0
        app.setFont(QFont("Segoe UI", 9))
    win = Reader(tmp_path)
    win.resize(830, 635)
    win.show()
    wait(win)
    win.reader.setPlainText("One sample.")
    win.update_counts()
    assert win.counts.text() == "2 words   ·   11 characters"
    def change():
        panel = app.activeModalWidget()
        panel.findChild(QSpinBox).setValue(17)
        panel.findChild(QCheckBox).click()
        panel.accept()
    QTimer.singleShot(60, change)
    win.settings()
    assert win.dark and win.zoom == 17
    win.clear()
    assert win.counts.text() == "0 words   ·   0 characters"
    assert win.go.isVisible() and not win.go.isEnabled()
    app.processEvents()  # Apply the new theme's font metrics and the resulting layout request.
    for widget in (win.go, win.review_btn, win.help_btn, win.clear_btn, win.paste_btn, win.theme):
        assert widget.width() >= widget.minimumSizeHint().width(), widget.text()
        assert widget.isVisible()
    assert win.reader.height() > 80 and win.rows.height() > 60
    win.close()


def test_local_help(tmp_path):
    app = QApplication.instance() or QApplication([])
    win = Reader(tmp_path)
    win.show()
    wait(win)
    result = []
    def inspect():
        panel = app.activeModalWidget()
        chapters = panel.findChild(QComboBox)
        text = panel.findChild(QTextBrowser)
        result.append((chapters.count(), text.openExternalLinks(), text.toPlainText()))
        panel.accept()
    QTimer.singleShot(60, inspect)
    win.help_center()
    win.close()
    assert result[0][:2] == (16, False)
    assert "Quick start" in result[0][2]
