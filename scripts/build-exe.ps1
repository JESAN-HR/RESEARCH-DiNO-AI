$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
& .\.venv\Scripts\python.exe -B -m tools.build_windows exe
if ($LASTEXITCODE) { throw 'Windows exe build failed. Check the first error above.' }
