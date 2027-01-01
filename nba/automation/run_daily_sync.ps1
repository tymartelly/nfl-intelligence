$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (
    Split-Path -Parent $PSScriptRoot
)

Set-Location $Root

$Python = Join-Path $Root ".venv\Scripts\python.exe"

$LogDirectory = Join-Path $Root "data\nba\automation\logs"

New-Item -ItemType Directory -Force $LogDirectory | Out-Null

$Log = Join-Path $LogDirectory (
    "daily_sync_" + (Get-Date -Format "yyyy-MM-dd") + ".log"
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

    Write-Host "NBA daily synchronization started:" (Get-Date)

    & $Python -m nba.data.collect_core

    if ($LASTEXITCODE -ne 0) {
        throw "Core collection failed."
    }

    & $Python -m nba.automation.ingest_completed_games

    if ($LASTEXITCODE -ne 0) {
        throw "Completed-game ingestion failed."
    }

    & $Python -m nba.automation.refresh_predictions

    if ($LASTEXITCODE -ne 0) {
        throw "Prediction refresh failed. Previous predictions retained."
    }

    & $Python -m nba.data.collect_depth_charts

    if ($LASTEXITCODE -ne 0) {
        throw "ESPN depth chart synchronization failed."
    }

    # Retrieve the official PDF after the database refresh.
    $Pointer = Join-Path $Root "data/nba/automation/latest_injury_download.json"
    $Previous = $null

    if (Test-Path $Pointer) {
        $Previous = [System.IO.File]::ReadAllBytes($Pointer)
    }

    try {

        if (Test-Path $Pointer) {
            Remove-Item $Pointer
        }

        & $Python -m nba.automation.injury_sync

        if ($LASTEXITCODE -ne 0) {
            throw "Fresh injury synchronization failed."
        }

        & $Python -m nba.automation.normalize_injuries

        if ($LASTEXITCODE -ne 0) {
            throw "Injury normalization failed."
        }

        Write-Host "PASS: Fresh injury synchronization verified."

    }
    catch {

        if ($null -ne $Previous) {
            [System.IO.File]::WriteAllBytes(
                $Pointer, $Previous
            )
        }
        elseif (Test-Path $Pointer) {
            Remove-Item $Pointer
        }

        throw
    }


    # Shared NBA projection refresh
    Write-Host "Refreshing saved NBA projections..."
    & $Python -m top_picks.publish_shared NBA

    if ($LASTEXITCODE -ne 0) {
        Write-Warning "NBA projection publication failed."
    }

    Write-Host "PASS: Daily synchronization complete."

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

