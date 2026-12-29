# Explicit research setup only. No user input is sent to the literature service.
$ErrorActionPreference = 'Stop'
$folder = Join-Path ([IO.Path]::GetTempPath()) 'research-dino-study-v02'
if ($folder -match '(?i)onedrive|dropbox|google drive|icloud') {throw "Choose unsynced TEMP storage."}
New-Item -ItemType Directory -Force -Path $folder | Out-Null
$destination = Join-Path $folder 'plos.json'
if (Test-Path -LiteralPath $destination) {throw "Research response already present. Use the local cache."}
$query = [Uri]::EscapeDataString('JOURNAL:"PLoS One" AND FIRST_PDATE:[2015-01-01 TO 2015-01-31] AND HAS_ABSTRACT:Y AND OPEN_ACCESS:Y')
$url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=$query&format=json&resultType=core&pageSize=1000"
curl.exe -fsSL --retry 2 --proto "=https" --proto-redir "=https" -o "$destination.partial" $url
if ($LASTEXITCODE) {throw "Europe PMC query unavailable."}
$response = Get-Content -Raw -Encoding UTF8 -LiteralPath "$destination.partial" | ConvertFrom-Json
if ($response.hitCount -ne $response.resultList.result.Count) {throw "Incomplete public result set."}
Move-Item -LiteralPath "$destination.partial" -Destination $destination
Write-Output "Public metadata records: $($response.hitCount)"
(Get-FileHash -LiteralPath $destination).Hash
