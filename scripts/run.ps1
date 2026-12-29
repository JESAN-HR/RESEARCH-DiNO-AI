$ErrorActionPreference='Stop'
$py = Join-Path $PSScriptRoot '../.venv/Scripts/python.exe'
& $py -m research_dino_a @args
exit $LASTEXITCODE
