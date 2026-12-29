# Explicit developer download only. The compiler stays in the ignored build directory.
$ErrorActionPreference='Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$root = Join-Path $PWD 'build\tools'
New-Item -ItemType Directory -Force $root | Out-Null
$folder = Join-Path $root 'inno-6.7.4'
if (Test-Path $folder) { throw 'Compiler destination exists. Check the existing tools first.' }
$download = Join-Path $root 'inno674.exe'
if (!(Test-Path $download)) {
    curl.exe -fsSL --proto '=https' --proto-redir '=https' 'https://github.com/jrsoftware/issrc/releases/download/is-6_7_4/innosetup-6.7.4.exe' -o $download
    if ($LASTEXITCODE) { throw 'Compiler download failed.' }
}
$sig = Get-AuthenticodeSignature $download
if ((Get-FileHash $download).Hash -ne 'A549929319F9120716677C685535CA4671E4B937B5FDC87E2585F32D8EB30E8C' -or
    $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notlike 'CN=Pyrsys B.V.,*') { throw 'Unverified compiler.' }
$p = Start-Process -WindowStyle Hidden -FilePath $download -Wait -PassThru -ArgumentList @(
    '/PORTABLE=1','/CURRENTUSER','/VERYSILENT','/NORESTART','/NOICONS','/SUPPRESSMSGBOXES',('/DIR="' + $folder + '"'))
if ($p.ExitCode -or !(Test-Path "$folder\ISCC.exe")) { throw 'Portable compiler extraction failed.' }
Write-Host 'Local Inno Setup compiler ready.'
