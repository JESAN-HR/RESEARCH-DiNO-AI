$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
& .\.venv\Scripts\python.exe -B -m tools.build_windows all
if ($LASTEXITCODE) { throw 'Windows all build failed. Check the first error above.' }
