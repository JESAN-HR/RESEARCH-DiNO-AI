$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
& .\.venv\Scripts\python.exe -B -m tools.build_windows portable
if ($LASTEXITCODE) { throw 'Windows portable build failed. Check the first error above.' }
