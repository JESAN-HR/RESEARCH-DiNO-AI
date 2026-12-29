param([switch]$LocalModel)
$ErrorActionPreference='Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$opts=@()
if ($LocalModel) { $opts += '--local-model' }
& .\.venv\Scripts\python.exe tools/portable.py @opts
if ($LASTEXITCODE) { throw "Build failed. Use an unused versioned destination." }
