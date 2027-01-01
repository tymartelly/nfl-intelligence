# Maintenance Guide

**Project:** NFL Intelligence

**Status:** Research-only structural baseline

**Generated:** 2026-12-17T19:25:02.356080+00:00

**Database SHA256:** `6fb15b5fa5992dabc281d0de23ebf6c237144442e1a70aa639a949e6e0d4d461`


Maintenance is a separate, explicitly authorized activity.
Normal research operation must not perform database
rebuilds, ingestion or external downloads.

## Approved database baseline


Database: `data/nfl_intelligence.duckdb`

Baseline evidence:
`pre_phase18_research_database_baseline.json`

Activation evidence:
`pre_phase18_database_activation.json`


## Verified rollback backup

Path: `C:\Users\tyler\nfl-intelligence\backups\phase17_final_activation_20261217_191617_360866\pre_activation_live.duckdb`

SHA256: `20bc1034d0fc05c3019620957f011acbf3834c8d4e654591eab6a0253b5564e8`

The rollback copy predates final consolidated activation. Restoring it would also remove the final integrated participation, defense, environment and central updates from the live database.

## Maintenance procedure


1. Obtain explicit approval for the maintenance scope.
2. Stop Streamlit and other database users.
3. Verify the live database fingerprint and WAL status.
4. Create and verify a complete backup.
5. Perform changes on a separate candidate database.
6. Validate schemas, identity keys and record counts.
7. Validate unaffected historical partitions.
8. Refresh dependent source manifests and fingerprints.
9. Verify feature eligibility restrictions.
10. Obtain explicit approval before candidate activation.
11. Activate using a staged, validated database copy.
12. Verify the activated database and preserve rollback evidence.

Never overwrite the approved database simply because a
candidate build completed without an exception.


## Dependency rebuild order


1. Primary source archive and schedule reconciliation.
2. Player historical actuals and performance features.
3. Participation and opportunity features.
4. Opponent-defense features.
5. Game-environment features.
6. Central feature context and registry metadata.
7. Source manifests and dependency fingerprints.
8. Position-specific research exports.
9. Structural and temporal evidence review.


## Source archive recovery

| Metric | Value |
| --- | --- |
| Recovered game | 2026_14_PIT_JAX |
| Recovered plays | 157 |
| Latest archive plays | 36228 |
| Latest archive games | 208 |
| Duplicate keys | 0 |
| Missing scored games | [] |

## Shared statistical filtering


For research metrics governed by the shared garbage-time
policy, exclude fourth- and third-quarter plays with
win probability below 0.10 or above 0.90.

Include overtime and retain null win probability values
with appropriate coverage accounting.

Do not silently assume every historical feature engine
has been independently proven numerically equivalent
to the shared filter.


## Authorization restrictions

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

