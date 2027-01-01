# Operating Guide

**Project:** NFL Intelligence

**Status:** Research-only structural baseline

**Generated:** 2026-12-17T19:25:02.356042+00:00

**Database SHA256:** `6fb15b5fa5992dabc281d0de23ebf6c237144442e1a70aa639a949e6e0d4d461`


The website currently operates under a research-only
structural baseline.

The following startup instructions are reserved for the
approved manual website acceptance procedure.

## Local environment


```powershell
Set-Location "$HOME\nfl-intelligence"
.\.venv\Scripts\Activate.ps1
```

Use the existing virtual environment. Do not reinstall
packages or refresh external data automatically.


## Verify database fingerprint


```powershell
Get-FileHash .\data\nfl_intelligence.duckdb -Algorithm SHA256
Test-Path .\data\nfl_intelligence.duckdb.wal
```

The fingerprint must match the approved baseline.
The WAL existence check must return False before startup.


## Start the local website


Disconnect external internet access for the protected
manual acceptance session.

```powershell
python -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open:

http://127.0.0.1:8501

Use only descriptive research and inspection controls.
Do not invoke training, forecast, refresh or maintenance
actions during acceptance.


## Shutdown


Press Ctrl+C in the Streamlit terminal.

After shutdown, verify the database fingerprint again
and confirm no WAL file remains.

If the fingerprint changes unexpectedly, stop further
operation and investigate before approving a new baseline.


## Operating restrictions

| Capability | Authorization |
| --- | --- |
| Historical descriptive research | Allowed |
| Read-only website inspection | Allowed |
| Model training | Disabled |
| Player prediction generation | Disabled |
| Forecast generation | Disabled |
| Production deployment | Disabled |
| External downloads | Separate approval required |
| Database maintenance | Separate approval required |

