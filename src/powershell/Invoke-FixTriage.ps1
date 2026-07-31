<#
.SYNOPSIS
    Fast PowerShell log triage tool for FIX protocol messages.
.EXAMPLE
    .\src\powershell\Invoke-FixTriage.ps1 -LogPath "logs\sample_fix.log"
#>

param (
    [Parameter(Mandatory=$true)]
    [string]$LogPath
)

if (-not (Test-Path $LogPath)) {
    Write-Error "Log file not found: $LogPath"
    exit 1
}

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "   POWERSHELL FIX TRIAGE: $LogPath" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan

# 1. Message Type Breakdown (Tag 35)
Write-Host "`n--- Message Type Counts (Tag 35) ---" -ForegroundColor Yellow
Get-Content $LogPath | Select-String -Pattern "35=([^|`t`x01]+)" -AllMatches | ForEach-Object {
    $_.Matches.Groups[1].Value
} | Group-Object | Sort-Object Count -Descending | Select-Object Count, @{Name="MsgType"; Expression={$_.Name}} | Format-Table -AutoSize

# 2. Execution Statuses (Tag 35=8 and Tag 39)
Write-Host "`n--- Execution Statuses (Tag 39 on Exec Reports) ---" -ForegroundColor Yellow
Get-Content $LogPath | Select-String -Pattern "35=8" | ForEach-Object {
    if ($_ -match "39=([^|`t`x01]+)") {
        $Matches[1]
    }
} | Group-Object | Sort-Object Count -Descending | Select-Object Count, @{Name="OrdStatus"; Expression={$_.Name}} | Format-Table -AutoSize

# 3. Top Traded Symbols (Tag 55)
Write-Host "`n--- Top Active Symbols (Tag 55) ---" -ForegroundColor Yellow
Get-Content $LogPath | Select-String -Pattern "55=([^|`t`x01]+)" -AllMatches | ForEach-Object {
    $_.Matches.Groups[1].Value
} | Group-Object | Sort-Object Count -Descending | Select-Object Count, @{Name="Symbol"; Expression={$_.Name}} | Format-Table -AutoSize