$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
& .\.venv\Scripts\python.exe -B -m tools.build_windows installer
if ($LASTEXITCODE) { throw 'Windows installer build failed. Check the first error above.' }
