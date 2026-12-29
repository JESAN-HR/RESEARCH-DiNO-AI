# Build time only. No credentials and no Hub cache.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot '..')
$spec = (Get-Content -Raw src/research_dino_a/registry.json | ConvertFrom-Json).desklib
$folder = "models/desklib"
New-Item -ItemType Directory -Force -Path $folder | Out-Null
foreach ($entry in $spec.files.PSObject.Properties) {
    $dest = Join-Path $folder $entry.Name
    if ((Test-Path -LiteralPath $dest) -and ((Get-FileHash -LiteralPath $dest).Hash -eq $entry.Value)) { continue }
    $uri = "$($spec.url)/resolve/$($spec.revision)/$($entry.Name)"
    curl.exe -fsSL --retry 3 --proto "=https" --proto-redir "=https" -o "$dest.partial" $uri
    if ($LASTEXITCODE -ne 0 -or (Get-FileHash -LiteralPath "$dest.partial").Hash -ne $entry.Value) {
        throw "Model download failed integrity check."
    }
    Move-Item -LiteralPath "$dest.partial" -Destination $dest -Force
}
Write-Host "Verified Desklib Academic v1.01."
