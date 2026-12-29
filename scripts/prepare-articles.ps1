# Use only public IDs from the preselected CC BY records.
$ErrorActionPreference='Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$folder = Join-Path ([IO.Path]::GetTempPath()) 'research-dino-study-v02'
$ids = .\.venv\Scripts\python.exe -c 'from tools.study_data import plos_groups;print(*[r["family"] for r in plos_groups()[1]],sep=chr(10))'
if ($LASTEXITCODE -ne 0 -or $ids.Count -ne 3) {throw 'Check source snapshot.'}
foreach ($id in $ids) {
    if ($id -notmatch '^PMC[0-9]+$') {throw 'Invalid public identifier.'}
    $dest = Join-Path $folder "$id.xml"
    if (Test-Path -LiteralPath $dest) {continue}
    curl.exe -fsSL --retry 2 --proto "=https" --proto-redir "=https" -o "$dest.partial" "https://www.ebi.ac.uk/europepmc/webservices/rest/$id/fullTextXML"
    if ($LASTEXITCODE) {throw "Article unavailable."}
    Move-Item -LiteralPath "$dest.partial" -Destination $dest
    (Get-FileHash -LiteralPath $dest).Hash
}
