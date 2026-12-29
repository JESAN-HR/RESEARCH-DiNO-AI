"""Native, session-only English manuscript reader."""
from bisect import bisect_left
import re
from pathlib import Path
from time import monotonic

from PySide6.QtCore import Qt, QThread, QTimer, QPoint
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap, QPolygon, QTextCursor
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QMessageBox, QPlainTextEdit, QProgressBar,
    QPushButton, QSplitter, QTextEdit, QVBoxLayout, QWidget, QMenu, QSpinBox,
    QScrollArea, QTextBrowser,
)

from . import NAME, VERSION
from .extract import Document, InputError, read_document
from .model import DEFAULT, SPEC, ROOT, Cancelled, ModelError, UNAVAILABLE, validate
from .prose import word_count
from .report import export
from .worker import run_isolated, WorkerError
from .scoring import EXCLUDED, LEGEND
from .storage import local_path, appears_synced, SYNC_WARNING

CHECKED = Qt.CheckState.Checked


def mark(size=64):
    image = QPixmap(size, size)
    image.fill(Qt.GlobalColor.transparent)
    p = QPainter(image)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(size / 64, size / 64)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor("#102f47"))
    p.drawRoundedRect(0, 0, 64, 64, 15, 15)
    p.translate(5, 3)
    p.scale(.88, .86)
    p.setBrush(QColor("#ffbf58"))
    for x, y in [(17, 32), (27, 28), (34, 19)]:
        p.drawPolygon(QPolygon([QPoint(x-6, y), QPoint(x-4, y-10), QPoint(x+5, y)]))
    p.setBrush(QColor("#47d4bd"))
    p.drawPolygon(QPolygon([QPoint(1, 27), QPoint(25, 36), QPoint(21, 49), QPoint(9, 42)]))
    p.drawEllipse(14, 26, 32, 25)
    p.drawRoundedRect(32, 9, 13, 36, 6, 6)
    p.drawRoundedRect(33, 7, 28, 18, 7, 7)
    for x in (19, 34):
        p.drawRoundedRect(x, 42, 8, 15, 3, 3)
    p.setBrush(QColor("#ffffff"))
    p.drawEllipse(44, 11, 6, 6)
    p.setBrush(QColor("#102f47"))
    p.drawEllipse(46, 12, 3, 3)
    p.setBrush(QColor("#ffbf58"))
    p.drawRoundedRect(10, 59, 45, 3, 1.5, 1.5)
    p.end()
    return image


def label(text, role=""):
    w = QLabel(text)
    w.setTextFormat(Qt.TextFormat.PlainText)
    w.setObjectName(role)
    w.setWordWrap(True)
    return w


def button(text, callback, shortcut=None):
    b = QPushButton(text)
    b.clicked.connect(callback)
    if shortcut:
        b.setShortcut(shortcut)
        b.setToolTip(shortcut)
    return b


class Picker(QDialog):
    """In-memory folder navigation avoids system recent-file and dialog history."""
    def __init__(self, parent, mode):
        super().__init__(parent)
        self.setWindowTitle(mode)
        self.mode = mode
        self.resize(580, 420)
        layout = QVBoxLayout(self)
        layout.addWidget(label("Choose a local folder. Synced folders may upload your files."))
        top = QHBoxLayout()
        layout.addLayout(top)
        self.address = QLineEdit()
        self.address.setAccessibleName("Folder")
        self.address.returnPressed.connect(self.navigate)
        top.addWidget(self.address)
        top.addWidget(button("Go", self.navigate))
        top.addWidget(button("Up", lambda: self.show_folder(self.folder.parent)))
        self.entries = QListWidget()
        self.entries.setAccessibleName("Local files and folders")
        self.entries.itemActivated.connect(self.activate)
        self.entries.currentItemChanged.connect(self.select)
        layout.addWidget(self.entries)
        self.name = QLineEdit("review.pdf" if mode == "Export PDF" else "")
        self.name.setAccessibleName("File name")
        self.name.setPlaceholderText("Choose TXT, DOCX or PDF")
        layout.addWidget(self.name)
        self.name.setVisible(mode != "Use model folder")
        self.info = label("")
        layout.addWidget(self.info)
        layout.addWidget(button(mode, self.choose))
        for b in self.findChildren(QPushButton):
            b.setAutoDefault(False)
        self.folder = Path.home()
        self.show_folder(self.folder)

    def navigate(self):
        self.show_folder(Path(self.address.text()))

    def show_folder(self, path):
        try:
            if path.drive.startswith("\\\\") or not path.is_absolute():
                raise OSError
            entries = sorted(local_path(path).iterdir(), key=lambda p: p.name.lower())
        except OSError:
            self.info.setText("Choose an accessible local folder.")
            return
        self.info.clear()
        self.folder = path
        self.address.setText(str(path))
        self.entries.clear()
        for p in entries:
            if p.name.startswith(".") or p.is_symlink() or p.is_junction():
                continue
            if p.is_dir() or (self.mode == "Open document" and p.suffix.lower() in (".txt", ".pdf", ".docx")):
                row = QListWidgetItem(("▸  " if p.is_dir() else "    ") + p.name)
                row.setData(Qt.ItemDataRole.UserRole, p)
                self.entries.addItem(row)
        if self.mode == "Open document":
            self.name.clear()

    def select(self, row):
        if row and self.mode == "Open document":
            p = row.data(Qt.ItemDataRole.UserRole)
            self.name.setText(p.name if p.is_file() else "")

    def activate(self, row):
        p = row.data(Qt.ItemDataRole.UserRole)
        if p.is_dir():
            self.show_folder(p)
        else:
            self.choose()

    def choose(self):
        if self.address.text() != str(self.folder):
            self.navigate()
            return
        self.path = self.folder
        if self.mode != "Use model folder":
            name = self.name.text().strip()
            if not name or name != Path(name).name or ":" in name:
                self.info.setText("Enter a file name in the selected folder.")
                return
            self.path /= name
            if self.mode == "Export PDF" and (self.path.exists() or self.path.suffix.lower() != ".pdf"):
                self.info.setText("Use a new file name ending in .pdf.")
                return
            if self.mode == "Export PDF" and appears_synced(self.path):
                answer = QMessageBox.warning(self, "Synced folder", SYNC_WARNING + " Save anyway?",
                                             QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                             QMessageBox.StandardButton.No)
                if answer != QMessageBox.StandardButton.Yes:
                    return
        self.accept()


class Task(QThread):
    """One task at a time. A single progress slot replaces queued updates."""
    def __init__(self, action):
        super().__init__()
        self.action = action
        self.output = None
        self.error = ""
        self.progress = None
        self.started_at = monotonic()

    def update(self, done, total):
        self.progress = done, total

    def run(self):
        try:
            self.output = self.action(self)
        except Cancelled:
            self.error = "Cancelled. Incomplete job."
        except (ModelError, InputError, WorkerError) as exc:
            self.error = str(exc)
        except MemoryError:
            self.error = "Incomplete job. Insufficient memory."
        except Exception:
            self.error = "Incomplete job. Check the document, local model and destination."
        finally:
            self.action = None


class Reader(QWidget):
    def __init__(self, pack=DEFAULT):
        super().__init__()
        self.setWindowTitle(NAME)
        self.setWindowIcon(QIcon(mark()))
        view = self.screen().availableGeometry()
        self.resize(min(1090, view.width()-20), min(740, view.height()-45))
        self.pack = pack
        self.ready = False
        self.job = self.result = self.doc = None
        self.parts = []
        self.crlf, self.astral = [], []
        self.dark = False
        self.closing = False
        self.zoom = 12
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        body = QWidget()
        body.setMinimumSize(780, 595)
        scroll.setWidget(body)
        outer.addWidget(scroll)
        main = QVBoxLayout(body)
        main.setContentsMargins(20, 15, 20, 16)
        main.setSpacing(12)
        top = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(mark().scaled(42, 42, Qt.AspectRatioMode.KeepAspectRatio,
                                     Qt.TransformationMode.SmoothTransformation))
        top.addWidget(logo)
        top.addWidget(label(NAME, "title"))
        top.addStretch()
        self.theme = button("Dark mode", self.toggle)
        self.help_btn = QPushButton("Help")
        menu = QMenu(self.help_btn)
        guide = menu.addAction("Offline guide")
        guide.setShortcut("F1")
        guide.triggered.connect(self.help_center)
        self.addAction(guide)
        menu.addAction("About " + NAME).triggered.connect(self.about)
        self.help_btn.setMenu(menu)
        for b in (button("A−", lambda: self.scale(-1), "Ctrl+-"),
                  button("A+", lambda: self.scale(1), "Ctrl+="), self.theme,
                  button("Settings", self.settings, "Ctrl+,"), self.help_btn):
            top.addWidget(b)
        main.addLayout(top)
        info = QHBoxLayout()
        info.addWidget(label("Offline CPU   /   No history   /   English", "accent"), 1)
        self.counts = label("0 words   ·   0 characters")
        self.counts.setAccessibleName("Preview size")
        self.counts.setWordWrap(False)
        info.addWidget(self.counts)
        main.addLayout(info)
        self.count_timer = QTimer(self)
        self.count_timer.setSingleShot(True)
        self.count_timer.timeout.connect(self.update_counts)
        actions = QHBoxLayout()
        self.open_btn = button("Open file", self.open_doc, "Ctrl+O")
        self.pack_btn = button("Model folder", self.choose_pack)
        self.clear_btn = button("Clear", self.clear, "Ctrl+Shift+Delete")
        self.review_btn = button("Review selection", self.preview, "Ctrl+R")
        self.go = button("Analyze", self.analyze, "Ctrl+Return")
        self.go.setObjectName("primary")
        self.cancel = button("Cancel", self.stop, "Esc")
        self.paste_btn = button("Paste", self.paste)
        for widget in (self.open_btn, self.paste_btn, self.pack_btn, self.clear_btn):
            actions.addWidget(widget)
        actions.addStretch()
        for widget in (self.review_btn, self.go, self.cancel):
            actions.addWidget(widget)
        main.addLayout(actions)
        self.reader = QPlainTextEdit()
        self.reader.setAccessibleName("Manuscript")
        self.reader.setPlaceholderText("Paste your English draft here or open a TXT, DOCX or PDF file.\n\n"
                                       "Check the extracted text and review any exclusions before scanning.")
        self.reader.setUndoRedoEnabled(False)
        self.reader.setAcceptDrops(False)
        self.reader.setTabChangesFocus(True)
        self.reader.textChanged.connect(self.edited)
        self.scale(0)
        split = QSplitter()
        split.addWidget(self.reader)
        side = QWidget()
        pane = QVBoxLayout(side)
        pane.setContentsMargins(12, 0, 0, 0)
        self.heading = label("Before you scan", "heading")
        self.model_label = label(SPEC["name"])
        self.summary = label("")
        self.hint = label("")
        self.filters = QComboBox()
        self.filters.setAccessibleName("Show findings")
        self.filters.addItems(["All passages", "Analyzed", "Excluded"])
        self.filters.currentIndexChanged.connect(self.filter_rows)
        self.rows = QListWidget()
        self.rows.setAccessibleName("Selection or results. Choose an item to jump.")
        self.rows.setWordWrap(True)
        self.rows.setMinimumHeight(94)
        self.rows.currentRowChanged.connect(self.jump)
        self.rows.itemChanged.connect(self.remember_choice)
        self.reset_btn = button("Reset selection", self.reset_selection)
        self.summary_only = QCheckBox("Summary only")
        self.excerpts = QCheckBox("Include excluded excerpts this time")
        self.excerpts.setToolTip("Includes manually unchecked text in this full report.")
        self.summary_only.toggled.connect(self.export_mode)
        self.pdf = button("Export PDF", self.save, "Ctrl+S")
        for item in (self.heading, self.model_label, self.summary, self.hint, self.filters,
                     self.rows, self.reset_btn, self.summary_only, self.excerpts, self.pdf):
            pane.addWidget(item)
        split.addWidget(side)
        split.setChildrenCollapsible(False)
        split.setSizes([675, 340])
        main.addWidget(split, 1)
        self.bar = QProgressBar()
        main.addWidget(self.bar)
        self.status = label("Ready")
        main.addWidget(self.status)
        self.timer = QTimer(self)
        self.timer.setInterval(200)
        self.timer.timeout.connect(self.tick)
        self.style_reader()
        self.edited()
        self.check_pack(pack)

    def style_reader(self):
        bg, paper, ink, edge, accent, selected = (
            ("#101e30", "#182b40", "#f1f6fb", "#40546b", "#7bddd0", "#235469")
            if self.dark else ("#f1f5f7", "#ffffff", "#162e46", "#c7d5df", "#00695f", "#c3e8e4"))
        self.setStyleSheet(f"""
            QWidget {{ background: {bg}; color: {ink}; }}
            QLabel#title {{ font-size: 17pt; font-weight: bold; }}
            QMenu {{ padding: 6px; border: 1px solid {edge}; }}
            QMenu::item {{ padding: 8px 16px; }}
            QMenu::item:selected {{ background: {selected}; }}
            QPushButton::menu-indicator {{width: 0px;}}
            QTextBrowser {{ padding: 14px; background: {paper}; border-radius: 8px; }}
            QLabel#heading {{ font-size: 14pt; font-weight: bold; }}
            QLabel#accent {{ color: {accent}; font-weight: bold; }}
            QPushButton, QLineEdit, QComboBox, QPlainTextEdit, QListWidget {{
                border: 1px solid {edge}; background: {paper}; border-radius: 6px; padding: 7px; }}
            QPlainTextEdit {{ padding: 14px; selection-background-color: #186a72; selection-color: white; }}
            QPushButton#primary {{ background: #00695f; color: white; padding: 8px 18px; }}
            QPushButton:disabled, QPushButton#primary:disabled {{background:{bg};color:#748698;}}
            QPushButton:focus, QListWidget:focus, QPlainTextEdit:focus, QPushButton:hover {{
                border: 2px solid {accent}; }}
            QListWidget::item {{ padding: 7px 3px; border-bottom: 1px solid {edge}; }}
            QListWidget::item:selected {{background:{selected};color:{ink};}}
            QListWidget::indicator, QCheckBox::indicator {{width: 14px; height: 14px;}}
            QListWidget::indicator:unchecked, QCheckBox::indicator:unchecked {{
                border: 1px solid {accent}; border-radius: 2px; background: {paper};}}
            QProgressBar {{text-align:center;}} QProgressBar::chunk {{background: #33877b;}}
        """)
        self.theme.setText("Light mode" if self.dark else "Dark mode")
        self.highlight()

    def scale(self, change):
        self.zoom = min(28, max(9, self.zoom+change))
        self.reader.setFont(QFont("Georgia", self.zoom))

    def toggle(self):
        self.dark = not self.dark
        self.style_reader()

    def paste(self):
        self.reader.paste()
        self.reader.setFocus()

    def update_counts(self):
        text = self.reader.toPlainText()
        self.counts.setText(f"{word_count(text):,} words   ·   {len(text):,} characters")

    def settings(self):
        panel = QDialog(self)
        panel.setWindowTitle("Session settings")
        layout = QVBoxLayout(panel)
        layout.addWidget(label("Reading preferences", "heading"))
        layout.addWidget(label("These settings last until you close the reader."))
        dark = QCheckBox("Dark mode")
        dark.setChecked(self.dark)
        dark.toggled.connect(lambda checked: self.toggle() if checked != self.dark else None)
        layout.addWidget(dark)
        layout.addWidget(label("Manuscript text size"))
        size = QSpinBox()
        size.setAccessibleName("Manuscript size in points")
        size.setRange(9, 28)
        size.setValue(self.zoom)
        size.valueChanged.connect(lambda n: self.scale(n-self.zoom))
        layout.addWidget(size)
        layout.addWidget(label("Offline processing and history protection are always on."))
        layout.addWidget(button("Done", panel.accept))
        panel.exec()
        panel.deleteLater()

    def help_center(self):
        panel = QDialog(self)
        panel.setWindowTitle(NAME + "  /  Offline guide")
        panel.resize(min(self.width(), 820), min(self.height(), 620))
        layout = QVBoxLayout(panel)
        chapters = QComboBox()
        chapters.setAccessibleName("Guide chapter")
        text = QTextBrowser()
        text.setOpenLinks(False)
        text.setOpenExternalLinks(False)
        text.setAccessibleName("Offline manual")
        layout.addWidget(chapters)
        layout.addWidget(text)
        layout.addWidget(button("Close", panel.accept))
        folder = ROOT / "help" if (ROOT / "help").is_dir() else ROOT / "docs"
        files = sorted(folder.glob("[0-9][0-9]-*.md"))
        for path in files:
            chapters.addItem(path.stem.replace("-", " ").title())
        def show(index):
            try:
                text.setMarkdown(files[index].read_text("utf-8"))
            except (IndexError, OSError, UnicodeError):
                text.setPlainText("Help files missing. Restore the complete reader folder. "
                                  "Open a document, review the selection and choose Analyze.")
        chapters.currentIndexChanged.connect(show)
        show(0)
        panel.exec()
        panel.deleteLater()

    def about(self):
        QMessageBox.information(self, NAME, f"{NAME}   {VERSION}\n{SPEC['name']}  •  English\n"
                                "Local experimental review. No validated calibration.\n"
                                "Cannot prove authorship, originality or misconduct.\n"
                                "AI editing and formal writing can affect scores.")

    def pick(self, mode):
        dialog = Picker(self, mode)
        try:
            if dialog.exec():
                return dialog.path
        finally:
            dialog.deleteLater()

    def export_mode(self):
        if self.summary_only.isChecked():
            self.excerpts.setChecked(False)
        self.excerpts.setVisible(self.result is not None and not self.summary_only.isChecked())

    def buttons(self):
        idle = self.job is None
        has_text = not self.reader.document().isEmpty()
        for btn in (self.open_btn, self.paste_btn, self.pack_btn, self.clear_btn):
            btn.setEnabled(idle)
        self.go.setEnabled(idle and has_text and self.ready)
        self.review_btn.setEnabled(idle and has_text)
        self.reset_btn.setVisible(bool(self.choices))
        self.reset_btn.setEnabled(idle)
        self.pdf.setEnabled(idle and self.result is not None)
        self.summary_only.setVisible(self.result is not None)
        self.summary_only.setEnabled(idle)
        self.excerpts.setEnabled(idle)
        self.export_mode()
        self.pdf.setVisible(self.result is not None)
        self.filters.setVisible(self.result is not None)
        self.cancel.setVisible(not idle and self.task_name != "Exporting")
        self.bar.setVisible(not idle)
        self.reader.setReadOnly(not idle)
        self.rows.setEnabled(idle)

    def start(self, name, action, finish):
        if self.job:
            return
        self.task_name = name
        self.job = Task(action)
        self.finish = finish
        self.job.finished.connect(self.done)
        self.buttons()
        self.tick()
        self.timer.start()
        self.job.start()

    def tick(self):
        job = self.job
        if not job:
            return
        words = ""
        if job.progress and job.progress[1]:
            done, total = job.progress
            self.bar.setRange(0, 1000)
            self.bar.setValue(1000*done//total)
            words = f"   •   {done:,} of {total:,} words"
        else:
            self.bar.setRange(0, 0)
        self.status.setText(f"{self.task_name}{words}   •   {monotonic()-job.started_at:.0f} s")

    def stop(self):
        if self.job and self.task_name != "Exporting":
            self.task_name = "Cancelling after this step"
            self.job.requestInterruption()

    def done(self):
        self.timer.stop()
        job, self.job = self.job, None
        job.wait()
        finish, self.finish = self.finish, None
        if self.closing:
            self.close()
        elif job.error or self.task_name.startswith("Cancelling"):
            self.status.setText(job.error or "Cancelled. Incomplete job.")
            if job.error == UNAVAILABLE:
                self.ready = False
                self.model_label.setText(UNAVAILABLE)
        else:
            finish(job.output)
        job.output = None
        job.deleteLater()
        self.buttons()

    def check_pack(self, path):
        def checked(folder):
            self.pack = folder
            self.ready = True
            self.model_label.setText(SPEC["name"] + "  •  Verified")
            self.status.setText("Model ready. Documents stay on this computer.")
        self.start("Checking model integrity", lambda j: validate(path, j.isInterruptionRequested), checked)

    def choose_pack(self):
        if folder := self.pick("Use model folder"):
            self.check_pack(folder)

    def open_doc(self):
        if path := self.pick("Open document"):
            self.start("Reading document", lambda j: read_document(path, j.isInterruptionRequested), self.load)

    def load(self, doc):
        self.edited()
        self.reader.setPlainText(doc.text)
        self.doc = doc
        self.preview()

    def remember_choice(self, row):
        if self.result is not None or self.job:
            return
        index = self.rows.row(row)
        if 0 <= index < len(self.parts):
            part = self.parts[index]
            self.choices[part.start, part.end] = row.checkState() == CHECKED
            self.buttons()

    def reset_selection(self):
        self.choices.clear()
        self.preview()

    def edited(self):
        if self.reader.document().isEmpty():
            self.count_timer.stop()
            self.update_counts()
        else:
            self.count_timer.start(220)
        # A new revision owns a fresh span map, even when the new file is identical.
        self.choices = {}
        self.excerpts.setChecked(False)
        self.doc = self.result = None
        self.parts = []
        self.crlf, self.astral = [], []
        self.rows.clear()
        self.reader.setExtraSelections([])
        self.heading.setText("Before you scan")
        self.summary.setText("Review selection to change which paragraphs are included.")
        self.hint.setText("Use English prose. Scores are experimental and cannot establish authorship.")
        self.status.setText("Ready for preview.")
        self.buttons()

    def clear(self):
        self.reader.clear()
        self.edited()
        self.summary_only.setChecked(False)
        self.filters.setCurrentIndex(0)
        self.status.setText("Session cleared.")
        self.reader.setFocus()

    def preview(self):
        self.result = None
        self.excerpts.setChecked(False)
        self.doc = self.doc or Document(self.reader.toPlainText())
        self.crlf = [m.start()+1 for m in re.finditer(r"\r\n", self.doc.text)]
        self.astral = [m.start() for m in re.finditer(r"[\U00010000-\U0010ffff]", self.doc.text)]
        self.parts = self.doc.parts
        self.rows.clear()
        self.reader.setExtraSelections([])
        self.heading.setText("Review selection")
        self.summary.setText(f"{word_count(self.doc.text):,} words in preview. Check a paragraph to include it.")
        self.hint.setText(self.doc.warning or "Check the reading order and verify that the draft is in English.")
        for b in self.parts:
            row = QListWidgetItem(f"{b.location}   {b.reason or 'Prose'}")
            include = self.choices.get((b.start, b.end), not b.reason)
            row.setCheckState(CHECKED if include else Qt.CheckState.Unchecked)
            self.rows.addItem(row)
        self.status.setText("Selection ready. Analyze when the preview looks right.")
        self.buttons()

    def analyze(self):
        if not self.ready or self.job:
            return
        if not self.parts or self.result:
            self.preview()
        overrides = {part.paragraph: self.choices[part.start, part.end] for part in self.parts
                     if (part.start, part.end) in self.choices}
        doc, parts, folder = self.doc, self.parts, self.pack

        def work(j):
            return run_isolated(folder, doc.text, parts, overrides, j.update, j.isInterruptionRequested)
        self.start("Analyzing on CPU", work, self.show_result)

    def show_result(self, result):
        self.result = result
        self.rows.clear()
        self.heading.setText("Review results")
        s = result.summary
        self.summary.setText(f"{s['eligible']:,} analyzed   •   {s['excluded']:,} excluded\n" + s["message"])
        self.hint.setText((result.warning + " " + LEGEND + " Raw scores are experimental.").strip())
        for i, f in enumerate(result.findings, 1):
            value = f"raw {f.raw:.4f}" if f.raw is not None else f.reason
            if f.manual_exclusion:
                value = "Unchecked" + (f" ({f.reason})" if f.reason != "User selection" else "")
            if f.context:
                value += f" with context from {f.context_location}"
            self.rows.addItem(f"{i}   {f.status}   •   {value}\n{f.location}   •   {f.words:,} {'word' if f.words == 1 else 'words'}")
        self.filters.setCurrentIndex(0)
        self.highlight()
        self.status.setText("Review complete. Formal writing and AI editing may affect results.")
        self.buttons()

    def filter_rows(self):
        if self.result:
            for i, f in enumerate(self.result.findings):
                choice = self.filters.currentIndex()
                self.rows.item(i).setHidden(bool(choice and (choice == 1) == (f.status == EXCLUDED)))

    def cursor(self, a, b):
        # Qt uses UTF-16 code units and collapses CRLF into one paragraph break.
        def units(value):
            return value - bisect_left(self.crlf, value) + bisect_left(self.astral, value)
        c = self.reader.textCursor()
        c.setPosition(units(a))
        c.setPosition(units(b), QTextCursor.MoveMode.KeepAnchor)
        return c

    def jump(self, row):
        if row < 0:
            return
        item = (self.result.findings if self.result else self.parts)[row]
        c = self.cursor(item.start, item.end)
        self.reader.setTextCursor(c)
        self.reader.centerCursor()

    def highlight(self):
        selections = []
        if self.result:
            for i, f in enumerate(self.result.findings):
                extra = QTextEdit.ExtraSelection()
                extra.cursor = self.cursor(f.start, f.end)
                if f.status == EXCLUDED:
                    color = "#354356" if self.dark else "#e5e9ee"
                else:
                    color = ("#694821", "#584026")[i % 2] if self.dark else ("#ffebbd", "#fff3da")[i % 2]
                extra.format.setBackground(QColor(color))
                selections.append(extra)
        self.reader.setExtraSelections(selections)

    def save(self):
        if path := self.pick("Export PDF"):
            text, result, brief = self.doc.text, self.result, self.summary_only.isChecked()
            include = self.excerpts.isChecked() and not brief
            self.excerpts.setChecked(False)
            self.start("Exporting", lambda j: export(path, text, result, brief, include_excluded=include),
                       lambda _: self.status.setText("PDF saved locally."))

    def closeEvent(self, event):
        if self.job:
            self.closing = True
            self.stop()
            event.ignore()
        else:
            self.clear()
            event.accept()


def launch(pack=DEFAULT):
    app = QApplication.instance() or QApplication([NAME])
    app.setStyle("Fusion")
    window = Reader(pack)
    window.show()
    return app.exec()
