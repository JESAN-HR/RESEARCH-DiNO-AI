param([string]$Python)
$ErrorActionPreference='Stop'
Set-Location (Join-Path $PSScriptRoot '..')
if (!(Test-Path .venv/Scripts/python.exe)) {
    if ($Python) { & $Python -m venv .venv } else { py -3.12 -m venv .venv }
    if ($LASTEXITCODE) { throw "Python 3.12 x64 required." }
}
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install --disable-pip-version-check --only-binary=:all: -r requirements-lock.txt
if ($LASTEXITCODE) { throw "Package installation failed." }
& $py -m pip install --no-build-isolation --no-index --no-deps -e .
if ($LASTEXITCODE) { throw "Application installation failed." }
& $py -m pip check
if ($LASTEXITCODE) { throw "Check dependencies." }
