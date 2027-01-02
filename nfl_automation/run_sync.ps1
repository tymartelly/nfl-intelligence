param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("daily", "hourly", "injuries")]
    [string]$Mode,

    [switch]$VerificationOnly
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$Python = Join-Path $Root ".venv\Scripts\python.exe"
$State = Join-Path $Root "data\current\feature_rebuilds\step7"
$Archive = Join-Path $Root "data\nfl_intelligence.duckdb"
$LogDir = Join-Path $Root "logs\nfl_automation"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

$Stamp = Get-Date -Format "yyyyMMdd_HHmmss_fff"
$Log = Join-Path $LogDir "${Mode}_${Stamp}.log"

$Mutex = New-Object System.Threading.Mutex(
    $false,
    "Local\NFLIntelligenceAutomation"
)

$Acquired = $false
$ExitCode = 0

function Invoke-PythonChecked {

    param([string[]]$Arguments)

    & $Python @Arguments

    if ($LASTEXITCODE -ne 0) {
        throw "Python failed: $Arguments"
    }
}

function Invoke-StatisticalRefresh {

    & $Python -m nfl_automation.verify_refresh

    $verifyExit = $LASTEXITCODE

    $report = Get-Content `
        (Join-Path $State "latest_refresh_verification.json") `
        -Raw | ConvertFrom-Json

    if ($report.season -ne 2026) {
        throw "Invalid statistical season."
    }

    if ($report.components.Count -ne 8) {
        throw "Invalid statistical component count."
    }

    if ($report.verified_models.Count -ne 10) {
        throw "Invalid model route count."
    }

    if ($report.automatic_model_training -ne $false) {
        throw "Automatic model training prohibited."
    }

    if ($report.weather_enabled -ne $false -or
        $report.historical_matchups_enabled -ne $false) {
        throw "Excluded statistical components detected."
    }

    if ($report.source_verification.missing.Count -gt 0) {
        throw "Required verified sources missing."
    }

    if ($verifyExit -eq 0 -and
        $report.status -eq "CURRENT_STATISTICS_VERIFIED") {

        Write-Host "Current statistics verified."
        Write-Host "No statistical rebuild required."

        return
    }

    if ($verifyExit -ne 2 -or
        $report.status -ne "REBUILD_REQUIRED") {

        throw "Unexpected statistical verification failure."
    }

    Write-Host "Changed statistical inputs detected."

    Invoke-PythonChecked -Arguments @(
        "-m",
        "nfl_automation.finalize_statistical_refresh",
        "--publish"
    )

    Invoke-PythonChecked -Arguments @(
        "-m",
        "nfl_automation.verify_refresh"
    )

    $report = Get-Content `
        (Join-Path $State "latest_refresh_verification.json") `
        -Raw | ConvertFrom-Json

    if ($report.status -ne "CURRENT_STATISTICS_VERIFIED" -or
        $report.statistical_changes.rebuild_required) {

        throw "Post-publication verification failed."
    }

    $script:StatisticsPublished = $true
    Write-Host "Statistical refresh publication: PASS"
}

Start-Transcript -Path $Log

try {

    $Acquired = $Mutex.WaitOne(
        [TimeSpan]::FromMinutes(60)
    )

    if (-not $Acquired) {
        throw "Another NFL synchronization is running."
    }

    $ArchiveBefore = (
        Get-FileHash $Archive -Algorithm SHA256
    ).Hash

    Write-Host "NFL synchronization: $Mode"
    Write-Host "Verification only: $VerificationOnly"
    Write-Host "Started: $(Get-Date)"

    if (-not $VerificationOnly) {

        switch ($Mode) {

            "daily" {

                Invoke-PythonChecked -Arguments @(
                    "nfl_source_sync.py",
                    "daily"
                )
            }

            "hourly" {

                Invoke-PythonChecked -Arguments @(
                    "nfl_source_sync.py",
                    "hourly"
                )

                Invoke-PythonChecked -Arguments @(
                    "nfl_schedule_refresh.py"
                )
            }

            "injuries" {

                Invoke-PythonChecked -Arguments @(
                    "nfl_source_sync.py",
                    "injuries"
                )
            }
        }
    }

    # A failed statistical rebuild must not skip the projection publish.
    # The snapshot is revision-gated, so it always matches the live DB it read.
    $StatisticalFailure = $null
    $StatisticsPublished = $false

    try {
        Invoke-StatisticalRefresh
    }
    catch {
        $StatisticalFailure = $_
        Write-Warning "Statistical refresh failed: $_"
    }

    # Full prediction regeneration is expensive. Run it only when the statistical
    # refresh published new inputs, or when no served snapshot exists yet.
    $SnapshotPresent = Test-Path (Join-Path $Root "data\top_picks\shared\nfl.json")

    if (-not $StatisticsPublished -and $SnapshotPresent) {
        Write-Host "Statistical inputs unchanged: saved NFL projections left unchanged."
    }
    else {
        Write-Host "Refreshing saved NFL projections..."
        & $Python -m top_picks.publish_shared NFL

        if ($LASTEXITCODE -ne 0) {
            Write-Warning "NFL projection publication failed."
        }
    }


    $ArchiveAfter = (
        Get-FileHash $Archive -Algorithm SHA256
    ).Hash

    if ($ArchiveBefore -ne $ArchiveAfter) {
        throw "Protected archive changed."
    }

    if ($StatisticalFailure) {
        throw $StatisticalFailure
    }

    Write-Host "PASS: NFL $Mode synchronization"

}
catch {

    Write-Host "FAIL: $_"
    $ExitCode = 1

}
finally {

    if ($Acquired) {
        $Mutex.ReleaseMutex()
    }

    $Mutex.Dispose()

    Write-Host "Finished: $(Get-Date)"

    Stop-Transcript
}

exit $ExitCode
