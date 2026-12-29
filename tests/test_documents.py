from zipfile import ZipFile, ZIP_DEFLATED

from pypdf import PdfReader, PdfWriter
import pytest

from research_dino_a import NAME
from research_dino_a.extract import read_document, InputError
from research_dino_a.report import export
from research_dino_a.scan import scan
from test_core import Fake


def test_report_and_pdf(tmp_path):
    text = "A synthetic <sample> & café. " * 160
    result = scan(text, Fake())
    for summary in (False, True):
        path = tmp_path / f"report-{summary}.pdf"
        export(path, text, result, summary)
        with pytest.raises(FileExistsError):
            export(path, text, result)
        pdf = PdfReader(path)
        assert pdf.metadata.author == NAME
        assert str(tmp_path) not in str(pdf.metadata)
        assert (len(pdf.pages) > 1) != summary
        doc = read_document(path)
        assert NAME in doc.text
        assert ("synthetic" in doc.text) != summary
        assert ("\f" in doc.text) != summary


@pytest.mark.parametrize("encrypted", [False, True])
def test_blank_pdf(tmp_path, encrypted):
    writer = PdfWriter()
    writer.add_blank_page(200, 200)
    if encrypted:
        writer.encrypt("test")
    path = tmp_path / "blank.pdf"
    writer.write(path)
    with pytest.raises(InputError, match="Encrypted" if encrypted else "OCR"):
        read_document(path)


def test_docx(tmp_path):
    path = tmp_path / "test.docx"
    with ZipFile(path, "w") as z:
        z.writestr("word/document.xml", """
        <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
        <w:body><w:p><w:r><w:t>Test</w:t><w:br w:type="page"/><w:t>Page two</w:t></w:r></w:p>
        <w:tbl><w:tr><w:tc><w:p><w:r><w:t>Cell</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
        </w:body></w:document>""")
    doc = read_document(path)
    assert doc.text == "Test\fPage two\nCell"
    assert doc.parts[-1].page == 2 and doc.parts[-1].reason == "Table cell"
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", "x" * 1000000)
    with pytest.raises(InputError, match="compressed"):
        read_document(path)


@pytest.mark.parametrize("suffix", [".docx", ".pdf"])
def test_malformed(tmp_path, suffix):
    path = tmp_path / ("test" + suffix)
    path.write_bytes(b"damaged file")
    with pytest.raises(InputError) as exc:
        read_document(path)
    assert str(path) not in str(exc.value)


def test_privacy_marker(tmp_path, caplog, capsys, disconnected):
    marker = "SYNTHETIC_MARKER_91d54c"
    scan((marker + " sample material. ") * 30, Fake())
    assert marker not in caplog.text
    captured = capsys.readouterr()
    assert marker not in captured.out + captured.err
    assert not disconnected
    for path in tmp_path.rglob("*"):
        if path.is_file():
            assert marker.encode() not in path.read_bytes()

def test_two_columns_preserve_preview_and_offsets(tmp_path):
    from reportlab.pdfgen.canvas import Canvas
    path = tmp_path / "columns.pdf"
    pdf = Canvas(str(path))
    for col, x in [("Left", 45), ("Right", 305)]:
        for i in range(12):
            pdf.drawString(x, 700-20*i, f"{col} column sentence number {i}.")
    pdf.showPage()
    pdf.save()
    doc = read_document(path)
    assert "column order" in doc.warning
    assert len(doc.parts) == 24
    for i, block in enumerate(doc.parts):
        column = "Left" if i < 12 else "Right"
        assert doc.text[block.start:block.end] == f"{column} column sentence number {i%12}."
    result = scan(doc.text, Fake(), parts=doc.parts)
    assert result.summary["eligible"] == 120 and result.summary["excluded"] == 0
