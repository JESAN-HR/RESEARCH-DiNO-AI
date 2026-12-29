# Read-only comparison against the trusted builder's portable.sha256.
param([Parameter(Mandatory=$true)][string]$Folder,
      [Parameter(Mandatory=$true)][string]$Manifest)
$ErrorActionPreference = 'Stop'
$base = (Get-Item -LiteralPath $Folder).FullName.TrimEnd('\') + '\'
$hash = [System.Security.Cryptography.SHA256]::Create()
$count = 0
$seen = @{}
try {
    foreach ($line in [System.IO.File]::ReadLines((Get-Item -LiteralPath $Manifest).FullName)) {
        if ($line -notmatch '^([a-f0-9]{64})  (.+)$') { throw 'Invalid checksum format.' }
        $expected = $Matches[1]
        $name = $Matches[2]
        if ($name.Contains(':') -or [System.IO.Path]::IsPathRooted($name)) { throw 'Invalid payload entry.' }
        $file = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine($base,$name))
        if (!$file.StartsWith($base, [System.StringComparison]::OrdinalIgnoreCase) -or $seen.ContainsKey($file)) {
            throw 'Invalid or duplicated payload entry.'
        }
        $seen.Add($file,$true)
        if (![System.IO.File]::Exists($file)) { throw "Payload file missing at entry $($count+1)." }
        $stream = [System.IO.File]::OpenRead($file)
        try { $actual = [BitConverter]::ToString($hash.ComputeHash($stream)).Replace('-','') }
        finally { $stream.Dispose() }
        if ($expected -ne $actual) { throw "Payload mismatch at entry $($count+1)." }
        $count++
    }
    foreach ($required in @('RESEARCH-DiNO-A.exe','runtime\pythonw.exe','models\desklib\model.safetensors','help\index.html')) {
        if (!$seen.ContainsKey($base+$required)) { throw 'Incomplete manifest.' }
    }
    Write-Host "$count expected payload files verified. Additional files are outside this check."
}
finally { $hash.Dispose() }
