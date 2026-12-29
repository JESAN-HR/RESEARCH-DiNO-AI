# Developer setup

Use a short local checkout outside cloud sync. These steps are for developers. End users can use the ready-made package from chapter 2.

## Prepare once with internet access

Use Windows x64, a full CPython 3.12 x64 installation with the Python launcher, .NET Framework 4.8 including its x64 C# compiler, and PowerShell permitted by local policy. Allow ample space for dependencies, model downloads and builds. Use PowerShell 7 if available. From the repository root run each command separately.

`.\scripts\setup.ps1`

`.\scripts\prepare-model.ps1`

`.\scripts\prepare-compiler.ps1`

Setup creates .venv and installs pinned wheels, including CPU PyTorch. Expect no broken requirements. The model command verifies eight required files. The compiler command verifies the signed Inno Setup archive before extracting portable tools. Skip compiler preparation if the verified folder already exists. Never lower execution policy to run a script.

## Check and launch offline

`$env:QT_QPA_PLATFORM='offscreen'`

`.\scripts\test.ps1 --tb=short -ra`

`.\.venv\Scripts\python.exe -B tools\reference.py`

Use a new PowerShell window for the visible reader. Run `.\scripts\run.ps1` to open it or `.\scripts\run.ps1 fixtures\demo.txt` for a synthetic console scan. Model tests can skip when weights are absent. The separate compiler integration test requires DINO_COMPILER_TEST set to 1.

## Update dependencies carefully

Prepare a separate environment. Check wheel availability, licenses, hashes, imported DLLs and CPU-only backend. Update requirements-lock.txt and pyproject.toml together. Repeat parity, privacy and package tests before accepting any new pin. Keep research-only dependencies in requirements-eval.txt.
