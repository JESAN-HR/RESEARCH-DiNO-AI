# Build the executable

## Choose your output

The double-click entry point BUILD-WINDOWS.cmd calls the project Python directly after setup. It uses the same offline build as `.\scripts\build-all.ps1`. It needs neither an execution-policy change nor a network connection. Read the final line before closing the build window.

For a launcher-only build, run `.\scripts\build-exe.ps1` from the project root. Look under `dist\v0.3.0\exe-*\` for RESEARCH-DiNO-A.exe and SHA256SUMS. This file needs the runtime and application folders beside it. Use the portable command to create a runnable folder.

`.\scripts\build-portable.ps1`

Expect a new folder under `dist\v0.3.0\portable-*\`. Inside, open `portable\RESEARCH-DiNO-A.exe`. Leave runtime, research_dino_a, help, models, notices and Start.cmd together. The model is private. Do not distribute these test files.

## How the build works

1. The driver checks Python architecture, dependency versions and local tools. It verifies the reference model for builds that include it.
2. The Windows .NET Framework compiler builds windows/Launcher.cs as an x64 windowed executable. The reader's artwork supplies the icon. The driver checks the executable type and icon resource.
3. The assembler copies the Python runtime, approved package list and local model. Python uses an isolated search path. The launcher opens pythonw without a console.
4. Portable checks exercise the worker and sample exports. The driver hashes the output and writes BUILD.json on success. A job directory without that file is incomplete.

## Change the version

Edit VERSION in src/research_dino_a/__init__.py and version in pyproject.toml together. Refresh the editable install, numbered guides, changelog, release tests and output examples. The launcher, installer and distribution directory derive their version from the package.
