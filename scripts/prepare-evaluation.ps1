# Developer-only download. Public model and dataset files only.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot '..')
function Get-CheckedAsset([string]$Url, [string]$File, [string]$Digest) {
    if ((Test-Path -LiteralPath $File) -and ((Get-FileHash -LiteralPath $File).Hash -eq $Digest)) { return }
    New-Item -ItemType Directory -Force -Path (Split-Path $File) | Out-Null
    curl.exe -fsSL --retry 3 --proto "=https" --proto-redir "=https" -o "$File.partial" $Url
    if ($LASTEXITCODE -ne 0 -or (Get-FileHash -LiteralPath "$File.partial").Hash -ne $Digest) {
        throw "Evaluation asset integrity failure."
    }
    Move-Item -LiteralPath "$File.partial" -Destination $File -Force
}
$models = Get-Content -Raw tools/candidates.json | ConvertFrom-Json
foreach ($entry in $models.PSObject.Properties) {
    $spec = $entry.Value
    foreach ($f in $spec.files.PSObject.Properties) {
        Get-CheckedAsset "$($spec.url)/resolve/$($spec.revision)/$($f.Name)" "models/$($entry.Name)/$($f.Name)" $f.Value
    }
}
$root = 'https://huggingface.co/datasets/SpeedAI-Lab/SciDet-Bench/resolve/5f0b7d0b1d38952e49c08f0d8fdbfd4575c04187'
Get-CheckedAsset "$root/data/human.parquet" "data/scidet/human.parquet" "aa2185b19f2f5f36c82e5301d6419e1626ea3109ffde094c99b07bc0c6f3f3b9"
Get-CheckedAsset "$root/data/ai.parquet" "data/scidet/ai.parquet" "6924cfd729fd0e7ba45c6b4d7b27a7e5bcda1847b12e2ef9568b45a3bf931416"
Get-CheckedAsset "$root/LICENSE" "data/scidet/LICENSE" "d8538805d13ad161097d45df8096f3e09c741d00fdac412b9906a0f54a1d9e39"
Write-Host "Verified evaluation assets."
