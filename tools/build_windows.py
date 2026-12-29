"""Private, network-free Windows build. Run from the repository root."""
import argparse
from hashlib import file_digest
from importlib.metadata import version
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import tomllib

from research_dino_a import VERSION
from research_dino_a.model import validate, DEFAULT
from . import portable

ROOT = portable.ROOT
CSC = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
ISCC = ROOT / "build/tools/inno-6.7.4/ISCC.exe"
COMPILER_HASH = "f02fa0e5f237b47d7ed1edae9b991866ec94fe02af61eb6a73e94f92fe8e0604"
EXE = "RESEARCH-DiNO-A.exe"
SETUP = f"RESEARCH-DiNO-A-Setup-{VERSION}-x64.exe"
GUIDES = ("Complete-Guide", "Developer-Guide", "User-Manual")


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def step(*args, **kwargs):
    print("Running", Path(args[0]).name, *args[1:3], flush=True)
    subprocess.run(args, cwd=ROOT, check=True, **kwargs)


def dependency_list():
    deps = {}
    for line in (ROOT / "requirements-lock.txt").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, pin = ("torch", "2.9.1+cpu") if line.startswith("torch @ ") else line.split("==")
        require(version(name) == pin, f"Check locked version of {name}")
        deps[name.lower().replace("_", "-")] = pin
    return deps


def preflight(target):
    require(sys.platform == "win32" and sys.version_info[:2] == (3, 12)
            and struct.calcsize("P") == 8 and not sys.flags.optimize, "Use 64-bit Python 3.12 without -O")
    require(Path(sys.prefix).resolve() == ROOT / ".venv", "Use the project environment")
    require(tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"] == VERSION,
            "Version mismatch")
    require(CSC.is_file(), "Missing .NET Framework x64 C# compiler")
    if target in ("installer", "all"):
        require(ISCC.is_file() and sha(ISCC) == COMPILER_HASH, "Run scripts/prepare-compiler.ps1 first")
    require(shutil.disk_usage(ROOT).free > (9 if target != "exe" else 1)*1024**3,
            "Insufficient build space")
    step(sys.executable, "-m", "pip", "check")
    deps = dependency_list()
    if target != "exe":
        validate(DEFAULT)
    return deps


def launcher(folder):
    from .branding import render
    render(folder)
    version_file = folder / "Version.cs"
    version_file.write_text(f'[assembly:System.Reflection.AssemblyVersion("{VERSION}.0")]\n'
                            f'[assembly:System.Reflection.AssemblyFileVersion("{VERSION}.0")]\n', "ascii")
    step(CSC, "/nologo", "/target:winexe", "/platform:x64", "/optimize+",
         "/reference:System.Windows.Forms.dll", "/win32icon:" + str(folder / "brand.ico"),
         "/out:" + str(folder / EXE), version_file, ROOT / "windows/Launcher.cs")
    import pefile
    with pefile.PE(str(folder / EXE)) as pe:
        require(pe.FILE_HEADER.Machine == 0x8664 and pe.OPTIONAL_HEADER.Subsystem == 2,
                "Launcher is not a windowed x64 executable")
        require(14 in {e.id for e in pe.DIRECTORY_ENTRY_RESOURCE.entries}, "Launcher icon missing")


def inventory(folder):
    records = {}
    for path in sorted(folder.rglob("*")):
        if path.is_symlink() or path.is_junction():
            raise ValueError("Do not package links")
        if path.is_file():
            key = path.relative_to(folder).as_posix()
            records[key] = (path.stat().st_size, sha(path))
    return records


def manifest(records, destination):
    with destination.open("x", encoding="utf-8") as fp:
        for key, (_, digest) in sorted(records.items()):
            fp.write(f"{digest}  {key}\n")


def installer(folder, payload, output, records):
    required = sum(size for size, _ in records.values()) + 256*1024**2
    options = dict(Version=VERSION, Payload=payload, Art=folder, Required=required,
                   Count=len(records), Longest=max(map(len, records))+1, LauncherHash=records[EXE][1],
                   ModelHash=records["models/desklib/model.safetensors"][1])
    require(not output.exists(), "Setup output already exists")
    output.mkdir()
    step(ISCC, "/Q", "/O" + str(output), *(f"/D{k}={v}" for k, v in options.items()),
         ROOT / "windows/Setup.iss")
    setup = output / SETUP
    require(setup.is_file() and not list(output.glob("*.bin")), "Expected one setup EXE")
    digest = sha(setup)
    print("Checking the embedded files in temporary storage. Setup must decline installation.", flush=True)
    # Deliberately omit silent-install flags. The verifier exits in InitializeSetup.
    result = subprocess.run([setup, "/DinoVerify=1"], timeout=1800, cwd=output)
    marker = output / "payload-verified.ok"
    require(result.returncode in (1, 2) and marker.is_file() and
            marker.read_text("ascii") == options["LauncherHash"], "Installer self-check failed")
    require(sha(setup) == digest, "Setup changed during validation")
    marker.unlink()
    manifest({SETUP: (setup.stat().st_size, digest)}, output / "SHA256SUMS")
    return {"setup_bytes": setup.stat().st_size, "setup_sha256": digest,
            "temporary_extraction_verified": True, "installed": False}


def build(target):
    os.environ.update(QT_QPA_PLATFORM="windows", PYTHONDONTWRITEBYTECODE="1",
                      PIP_NO_INDEX="1", PIP_DISABLE_PIP_VERSION_CHECK="1")
    os.environ.pop("DINO_SYNTHETIC_PREVIEW", None)
    deps = preflight(target)
    base = ROOT / "dist" / f"v{VERSION}"
    base.mkdir(parents=True, exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix=target+"-", dir=base))
    print("New private build", job.relative_to(ROOT), flush=True)
    info = dict(version=VERSION, target=target, unsigned=True, publish=False, python=sys.version.split()[0])
    with tempfile.TemporaryDirectory(prefix="Dino build ") as work:
        art = Path(work)
        if target in ("all", "installer"):
            step(sys.executable, "-B", "-m", "pytest", "-q", "-ra", "--tb=short",
                 env=dict(os.environ, DINO_COMPILER_TEST="1"))
            step(sys.executable, "-B", "tools/reference.py")
            info.update(tests="passed", cpu_reference="passed")
        launcher(art)
        if target == "exe":
            shutil.copy2(art / EXE, job / EXE)
            manifest(inventory(job), job / "SHA256SUMS")
        else:
            step(sys.executable, "-B", "-m", "tools.guides", "--out", job / "guides")
            payload = job / "portable"
            portable.build(payload, with_model=True, packages=deps)
            shutil.copy2(art / EXE, payload / EXE)
            shutil.copytree(job / "guides/help", payload / "help")
            user = "RESEARCH-DiNO-A-User-Manual.pdf"
            shutil.copy2(job / "guides" / user, payload / "help" / user)
            step(payload / "runtime/python.exe", "-B", "tools/repeat_portable.py", job / "samples")
            step(payload / "runtime/python.exe", "-B", "tools/verify_runtime.py")
            records = inventory(payload)
            manifest(records, job / "portable.sha256")
            info.update(portable_files=len(records), portable_bytes=sum(n for n, _ in records.values()),
                        launcher_sha256=records[EXE][1], isolated_checks="passed")
            if target in ("all", "installer"):
                info.update(installer(art, payload, job / "offline", records))
            require(records == inventory(payload), "Payload changed during build")
    (job / "BUILD.json").write_text(json.dumps(info, indent=2), "utf-8")
    print("Verified private build", job.relative_to(ROOT), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target", choices=("exe", "portable", "installer", "all"))
    build(parser.parse_args().target)
