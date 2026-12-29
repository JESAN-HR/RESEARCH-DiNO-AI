"""Assemble an allowlisted, local review handoff after verifying real synthetic outputs."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from pypdf import PdfReader

from research_dino_a import VERSION

root = Path(__file__).resolve().parents[1]
review = root / "output" / "pdf" / f"review-{VERSION}"
files = {name: root / name for name in ("STATUS.md", "PRIVACY.md", "CHANGELOG.md", "docs/MODELS.md",
                                         "docs/EVALUATION.md", "docs/STUDY-PLAN.md", "docs/PILOT-DETAILS.md")}
for name in ("full.pdf", "summary.pdf"):
    pdf = PdfReader(review / name)
    body = " ".join((" ".join(p.extract_text() for p in pdf.pages) +
                     str(pdf.metadata) + str(pdf.outline)).split())
    if (VERSION not in body or "112 analyzed words / 17 excluded words" not in body
            or "A separate note" in body or "unchecked." in body or "Yes." in body):
        raise SystemExit("Unexpected report content.")
    if ("The students" in body) != (name == "full.pdf"):
        raise SystemExit("Wrong report type.")
    files[name] = review / name
if not all(p.is_file() and p.is_relative_to(root) and not p.is_symlink() for p in files.values()):
    raise SystemExit("Incomplete review handoff.")
target = root / "output" / f"research-dino-a-{VERSION}-review.zip"
with ZipFile(target, "x", compression=ZIP_DEFLATED) as archive:
    for name, source in files.items():
        archive.writestr(name, source.read_bytes())
with ZipFile(target) as archive:
    assert set(archive.namelist()) == set(files)
    assert archive.testzip() is None
    assert all(archive.read(name) == source.read_bytes() for name, source in files.items())
print("Verified local review archive containing only the seven specified documents and two reports.")
