<#
.SYNOPSIS
Pemindaian awal read-only untuk satu drive (contoh: E:).
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$Drive
)

$root = "{0}:\" -f $Drive.TrimEnd('\', ':')
if (-not (Test-Path -LiteralPath $root)) {
    Write-Error "Drive tidak ditemukan: $root"
    exit 1
}

Write-Host "Memindai $root (read-only)..."

$autorun = Join-Path $root "autorun.inf"
if (Test-Path -LiteralPath $autorun) {
    Write-Host "[HIGH] autorun.inf ditemukan: $autorun"
}

Get-ChildItem -LiteralPath $root -Filter *.lnk -File -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host "[MEDIUM] Shortcut di root: $($_.FullName)"
}

$riskyExtensions = @(".vbs", ".ps1", ".bat", ".cmd", ".wsf", ".hta", ".exe", ".scr")
Get-ChildItem -LiteralPath $root -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $riskyExtensions -contains $_.Extension.ToLower() } |
    ForEach-Object {
        Write-Host "[MEDIUM] Ekstensi berisiko: $($_.FullName)"
    }
