$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (
    Split-Path -Parent $PSScriptRoot
)

Set-Location $Root

$Python = Join-Path $Root ".venv\Scripts\python.exe"

$LogDirectory = Join-Path $Root "data\nba\automation\logs"

New-Item -ItemType Directory -Force $LogDirectory | Out-Null

$Log = Join-Path $LogDirectory (
    "injury_sync_" + (Get-Date -Format "yyyy-MM-dd") + ".log"
)

$Mutex = New-Object System.Threading.Mutex(
    $false, "Local\NBAIntelligenceAutomation"
)

$Acquired = $false
$TranscriptStarted = $false

try {
    try {
        $Acquired = $Mutex.WaitOne(0)
    }
    catch [System.Threading.AbandonedMutexException] {
        $Acquired = $true
    }

    if (-not $Acquired) {
        Write-Host "Another NBA update is running. Retry on next scheduled execution."
        exit 1
    }

    Start-Transcript -Path $Log -Append
    $TranscriptStarted = $true


try {

    Write-Host "Injury synchronization started:" (Get-Date)

    & $Python -m nba.automation.injury_sync

    if ($LASTEXITCODE -ne 0) {
        throw "Official injury download failed."
    }

    & $Python -m nba.automation.normalize_injuries

    if ($LASTEXITCODE -ne 0) {
        throw "Official injury normalization failed."
    }

    Write-Host "PASS: Automatic injury synchronization complete."

}
finally {
    if ($TranscriptStarted) {
        Stop-Transcript
    }
}
}
finally {
    if ($Acquired) {
        $Mutex.ReleaseMutex()
    }

    $Mutex.Dispose()
}

