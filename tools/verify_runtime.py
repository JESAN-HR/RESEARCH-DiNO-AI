"""Exercise the packaged interpreter and import boundaries with synthetic files."""
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def main():
    base = Path(sys.executable).parent.parent
    assert sys.flags.isolated and all(Path(p).is_relative_to(base) for p in sys.path)
    assert (base / "help/index.html").is_file()
    assert len(list((base/"help").glob("[0-9][0-9]-*.md"))) == 16
    attempts = []
    def block(event, args):
        if event in {"socket.connect", "socket.sendto", "socket.getaddrinfo", "socket.gethostbyname"}:
            attempts.append(event)
            raise PermissionError("Unexpected network attempt")
    sys.addaudithook(block)
    with TemporaryDirectory(prefix="Local reader ") as temp:
        os.environ.update(HF_HOME=temp, TORCH_HOME=temp)
        from research_dino_a.extract import read_document
        from research_dino_a.model import Desklib, validate, ModelError
        from research_dino_a.report import export
        from research_dino_a.scan import scan
        from reportlab.pdfgen.canvas import Canvas
        from pypdf import PdfReader
        root = Path(temp)
        sentence = ("For every recorded sample, we compared the magnitude of |x| with the magnitude of "
                    "|y| to see whether the second sensor gave consistently larger readings under the "
                    "same laboratory conditions.")
        (root / "demo.txt").write_text(sentence, encoding="utf-8")
        with ZipFile(root/"demo.docx", "x") as archive:
            archive.writestr("word/document.xml",
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:body><w:p><w:r><w:t>'+sentence+'</w:t></w:r></w:p></w:body></w:document>')
        pdf = Canvas(str(root/"demo.pdf"))
        for n, line in enumerate((sentence[:sentence.index(" with")],sentence[sentence.index(" with"):sentence.index(" sensor")],
                                  sentence[sentence.index(" sensor"):])):
            pdf.drawString(40, 720-25*n, line.strip())
        pdf.save()
        model = Desklib()
        assert next(model.network.parameters()).device.type == "cpu"
        for ext in ("txt","docx","pdf"):
            doc = read_document(root / ("demo."+ext))
            result = scan(doc.text, model, parts=doc.parts)
            assert result.summary["eligible"] == 30 and result.summary["shares"] is None
            assert any(x.raw is not None for x in result.findings)
            export(root / ("report-"+ext+".pdf"), doc.text, result, summary_only=True)
            assert "recorded sample" not in PdfReader(root/("report-"+ext+".pdf")).pages[0].extract_text()
        try:
            validate(root / "no pack")
        except ModelError:
            pass
        else:
            raise AssertionError("Accepted missing model")
        assert not attempts
        print("Packaged CPU: TXT, DOCX, PDF, 30/30 math words each, summary privacy, no intercepted Python network attempts.")


if __name__ == "__main__":
    main()
