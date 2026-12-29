"""Assemble an allowlisted, local review handoff after verifying real synthetic outputs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from pypdf import PdfReader

from research_dino_a import VERSION

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("job", type=Path)
job = parser.parse_args().job.resolve(strict=True)
if job.parent != root / "dist" / f"v{VERSION}":
    raise SystemExit("Choose a versioned build folder")
review = job / "samples"
info = json.loads((job / "BUILD.json").read_text("utf-8"))
if info["version"] != VERSION or not info.get("temporary_extraction_verified"):
    raise SystemExit("Incomplete build")
files = {name: root / name for name in (
    "README.md", "STATUS.md", "CHANGELOG.md", "PRIVACY.md", "AGENTS.md", "ROADMAP.md", "LICENSE",
    "docs/MODELS.md", "docs/EVALUATION.md", "docs/STUDY-PLAN.md", "docs/PILOT-DETAILS.md",
    "docs/V03-PLAN.md", "docs/CROSSED-PLAN.md", "docs/CROSSED-RESULTS.md", "docs/THIRD-PARTY-REVIEW.md",
    "docs/V03-HANDOFF.md", "BUILD-WINDOWS.cmd", "windows/Launcher.cs", "windows/Setup.iss",
    "requirements-lock.txt", "requirements-eval.txt", "pyproject.toml", "tools/candidates.json",
    "src/research_dino_a/registry.json", "fixtures/demo.txt", "fixtures/review.txt")}
for folder, suffix, names in (
    ("scripts", ".ps1", "setup test run prepare-compiler prepare-model prepare-evaluation prepare-study prepare-articles build build-all build-exe build-portable build-installer verify-payload"),
    ("tools", ".py", "build_windows branding capture guides portable windows_qa repeat_portable verify_runtime review_bundle reference benchmark crossed crossed_tables pipeline compare scidet study_data study study_report pilot_tables evaluate"),
    ("tests", ".py", "conftest test_build_windows test_mathematical_prose test_crossed test_preferences test_desktop test_core test_documents test_evaluation test_model test_repeat test_storage test_worker"),
    ("src/research_dino_a", ".py", "__init__ __main__ desktop prose extract model report scan scoring storage worker")):
    for name in names.split():
        rel = f"{folder}/{name}{suffix}"
        files[rel] = root / rel
for name in ("BUILD.json","offline/SHA256SUMS","portable/THIRD-PARTY.txt"):
    files["verification/"+name] = job / name
for stem in ("Complete-Guide","User-Manual","Developer-Guide"):
    pdf_name = f"RESEARCH-DiNO-A-{stem}.pdf"
    files["guides/"+pdf_name] = job / "guides" / pdf_name
for name in ("selection.png","analysis.png","brand.png","index.html"):
    files["guides/help/"+name] = job / "guides/help" / name
chapters = ("QUICK-START INSTALLATION-GUIDE USER-MANUAL DEVELOPER-SETUP BUILD-EXECUTABLE "
            "BUILD-INSTALLER OFFLINE-USAGE MODEL-MANAGEMENT ARCHITECTURE DETECTION-METHODOLOGY "
            "EVALUATION-RESULTS PRIVACY-AND-SECURITY TROUBLESHOOTING UPDATE-AND-UNINSTALL RELEASE-CHECKLIST FAQ")
for n, topic in enumerate(chapters.split(),1):
    name = f"docs/{n:02}-{topic}.md"
    files[name] = root / name
    if files[name].read_bytes() != (job/"guides/help"/Path(name).name).read_bytes():
        raise SystemExit("Numbered guides changed since build")
for name in ("full.pdf", "summary.pdf"):
    pdf = PdfReader(review / name)
    body = " ".join((" ".join(p.extract_text() for p in pdf.pages) +
                     str(pdf.metadata) + str(pdf.outline)).split())
    if (VERSION not in body or "112 analyzed words / 17 excluded words" not in body
            or "A separate note" in body or "unchecked." in body or "Yes." in body):
        raise SystemExit("Unexpected report content.")
    if ("The students" in body) != (name == "full.pdf"):
        raise SystemExit("Wrong report type.")
    files["samples/"+name] = review / name
if not all(p.is_file() and p.resolve().is_relative_to(root) and not p.is_symlink()
           and p.stat().st_size < 5_000_000 for p in files.values()):
    raise SystemExit("Incomplete review handoff.")
target = root / "output" / f"research-dino-a-{VERSION}-review.zip"
target.parent.mkdir(exist_ok=True)
with ZipFile(target, "x", compression=ZIP_DEFLATED) as archive:
    for name, source in files.items():
        archive.writestr(name, source.read_bytes())
with ZipFile(target) as archive:
    assert set(archive.namelist()) == set(files)
    assert archive.testzip() is None
    assert all(archive.read(name) == source.read_bytes() for name, source in files.items())
print("Verified review files", len(files), "bytes", target.stat().st_size,
      "SHA-256", sha256(target.read_bytes()).hexdigest())
