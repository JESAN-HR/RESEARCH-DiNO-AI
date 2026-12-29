"""Render the reader's original vector mark at the native size of each icon."""
from struct import pack
from PySide6.QtCore import QBuffer, QIODevice, Qt
from PySide6.QtGui import QImage, QPainter, QColor, QFont
from PySide6.QtWidgets import QApplication

from research_dino_a.desktop import mark


def render(folder):
    app = QApplication.instance() or QApplication([])
    sizes = (16, 20, 24, 32, 40, 48, 64, 128, 256)
    images = []
    headers = [pack("<HHH", 0, 1, len(sizes))]
    offset = 6 + len(sizes)*16
    for size in sizes:
        buf = QBuffer()
        buf.open(QIODevice.WriteOnly)
        if not mark(size).save(buf, "PNG"):
            raise RuntimeError("Icon encoder failed")
        data = bytes(buf.data())
        headers.append(pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(data), offset))
        images.append(data)
        offset += len(data)
    (folder / "brand.ico").write_bytes(b"".join(headers + images))
    (folder / "brand.png").write_bytes(images[-1])
    for name, w, h in [("side", 328, 628), ("small", 110, 110)]:
        image = QImage(w, h, QImage.Format_RGB32)
        image.fill(QColor("#102f47" if name == "side" else "#ffffff"))
        p = QPainter(image)
        if name == "side":
            p.drawPixmap(58, 100, mark(212))
            p.setPen(QColor("white"))
            p.setFont(QFont("Segoe UI", 19, QFont.Bold))
            p.drawText(image.rect().adjusted(0, 316, 0, -230), Qt.AlignCenter, "RESEARCH-DiNO-A!")
            p.setPen(QColor("#83e3d5"))
            p.setFont(QFont("Segoe UI", 14))
            p.drawText(image.rect().adjusted(0, 420, 0, -60), Qt.AlignCenter, "Offline writing review")
            p.fillRect(0, h-10, w, 10, QColor("#47d4bd"))
        else:
            p.drawPixmap(7, 7, mark(96))
        p.end()
        if not image.save(str(folder / (name + ".bmp"))):
            raise RuntimeError("Wizard art export failed")
