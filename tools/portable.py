"""Assemble a local Windows test folder from the locked virtual environment."""
from importlib.metadata import distributions
from pathlib import Path
from shutil import copy2, copytree, ignore_patterns
import sys
import sysconfig

from research_dino_a import VERSION
from research_dino_a.model import DEFAULT, SPEC, validate

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "dist" / f"research-dino-a-{VERSION}"
BASE = Path(sys.base_prefix)
SITE = Path(sysconfig.get_path("purelib"))
RUNTIME = DEST / "runtime"


def build(destination=DEST, *, with_model=False, packages=None):
    DEST = destination
    RUNTIME = DEST / "runtime"
    assert sys.platform == "win32" and sys.version_info[:2] == (3, 12)
    assert SITE.is_relative_to(ROOT / ".venv")
    DEST.mkdir(parents=True, exist_ok=False)
    RUNTIME.mkdir()
    for name in ("python.exe", "pythonw.exe", "python3.dll", "python312.dll",
                 "vcruntime140.dll", "vcruntime140_1.dll", "LICENSE.txt"):
        copy2(BASE / name, RUNTIME / name)
    for name in ("DLLs", "Lib"):
        copytree(BASE / name, RUNTIME / name,
                 ignore=ignore_patterns("site-packages", "__pycache__", "test", "tests", "idlelib",
                                        "tkinter", "ensurepip", "turtledemo", "*.pyc"))
    # Use only the installed runtime distributions, retaining their notices and metadata.
    exclude = {"pip", "research-dino-a", "pytest", "iniconfig", "pygments", "pluggy",
               "pyinstaller", "pyinstaller-hooks-contrib", "pefile", "altgraph",
               "pywin32-ctypes", "psutil", "duckdb", "onnxruntime", "protobuf", "flatbuffers"}
    inventory = []
    for dist in distributions(path=[str(SITE)]):
        key = dist.name.lower().replace("_", "-")
        if key in exclude or (packages is not None and key not in packages):
            continue
        inventory.append(f"{dist.name} {dist.version}")
        for entry in dist.files or ():
            if ".." in entry.parts or "__pycache__" in entry.parts or entry.suffix in (".pyc", ".pth"):
                continue
            src = Path(dist.locate_file(entry)).resolve()
            if not src.is_file() or not src.is_relative_to(SITE):
                continue
            out = RUNTIME / "packages" / src.relative_to(SITE)
            out.parent.mkdir(parents=True, exist_ok=True)
            copy2(src, out)
    (DEST / "THIRD-PARTY.txt").write_text(
        "Local test build only. Retain original third-party notices under runtime/packages.\n"
        "Python license in runtime/LICENSE.txt. Redistribution review remains open.\n\n"
        + "\n".join(sorted(inventory)), encoding="utf-8")
    (RUNTIME / "python312._pth").write_text(".\nDLLs\nLib\npackages\n..\n", encoding="ascii")
    # Do not carry stray developer files, credentials or research datasets into the reader.
    source = ROOT / "src/research_dino_a"
    (DEST / "research_dino_a").mkdir()
    for module in [*source.glob("*.py"), source / "registry.json"]:
        copy2(module, DEST / "research_dino_a" / module.name)
    # Make the app-local MSVC libraries available to workers before Qt is imported.
    for library in (RUNTIME / "packages/PySide6").glob("*140*.dll"):
        if not (RUNTIME / library.name).exists():
            copy2(library, RUNTIME / library.name)
    for filename in ("PRIVACY.md", "README.md", "docs/MODELS.md", "LICENSE"):
        copy2(ROOT / filename, DEST / Path(filename).name)
    (DEST / "Start.cmd").write_text(
        '@echo off\nsetlocal DisableDelayedExpansion\ncd /d "%~dp0"\n'
        'start "" "runtime\\pythonw.exe" -B -m research_dino_a\n', encoding="ascii")
    if with_model:
        folder = validate(DEFAULT)
        dest = DEST / "models/desklib"
        dest.mkdir(parents=True)
        for name in SPEC["files"]:
            copy2(folder / name, dest / name)
        validate(dest)
    print("Prepared local test build.")


if __name__ == "__main__":
    build(with_model="--local-model" in sys.argv)
