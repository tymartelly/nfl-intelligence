# Feature Registry

**Project:** NFL Intelligence

**Status:** Research-only structural baseline

**Generated:** 2026-12-17T19:25:02.356002+00:00

**Database SHA256:** `6fb15b5fa5992dabc281d0de23ebf6c237144442e1a70aa639a949e6e0d4d461`


The central registry contains 7,296 definitions.
Of these, 6,836 are marked as candidate features.

Candidate status is not training approval.

The expanded research exports contain 7,980 feature
definitions per position because category-expanded
definitions differ from the central base registry.

## Source Engine

| Classification | Definitions |
| --- | --- |
| player | 2677 |
| environment | 2296 |
| defense | 1724 |
| participation | 599 |

## Feature Family

| Classification | Definitions |
| --- | --- |
| historical_variability | 1161 |
| efficiency | 672 |
| historical_coverage | 589 |
| position | 444 |
| unapproved_or_metadata | 434 |
| lagged_features | 384 |
| passing | 312 |
| tendencies | 292 |
| script | 272 |
| source_coverage | 252 |
| opponent | 252 |
| adjusted | 240 |
| weather | 216 |
| rolling_performance | 207 |
| coverage | 152 |
| rushing | 132 |
| offensive_line | 132 |
| volume | 120 |
| historical_role_trend | 120 |
| personnel | 108 |
| schedule | 96 |
| scoring | 84 |
| snap_history | 83 |
| season_performance | 76 |
| front | 72 |
| situational | 72 |
| pace | 52 |
| explosive | 48 |
| advanced_context | 43 |
| season_production | 41 |
| injury_reports | 33 |
| depth_roles | 30 |
| play_participation | 26 |
| weighted_efficiency | 23 |
| identity | 16 |
| actual_result | 10 |

## Source Classification

| Classification | Definitions |
| --- | --- |
| lagged_historical_research | 4020 |
| candidate_feature | 2217 |
| lagged_research_candidate | 467 |
| excluded | 434 |
| retrospective_observation | 66 |
| unverified_temporal_observation | 59 |
| identity_context | 16 |
| historical_outcome | 10 |
| metadata | 7 |

## Integration Status

| Classification | Definitions |
| --- | --- |
| research_candidate | 4143 |
| quarantined_temporal_review | 2349 |
| excluded_non_candidate | 460 |
| requires_category_expansion | 344 |

## Candidate Feature

| Classification | Definitions |
| --- | --- |
| True | 6836 |
| False | 460 |

## Current Game Excluded

| Classification | Definitions |
| --- | --- |
| True | 4487 |
| <NA> | 2809 |

## Research Only

| Classification | Definitions |
| --- | --- |
| True | 7296 |

## Pregame Feature Eligible

| Classification | Definitions |
| --- | --- |
| False | 7296 |

## Model Training Eligible

| Classification | Definitions |
| --- | --- |
| False | 7296 |

## Temporal catalog summary

The following counts describe recorded metadata, not independent proof of historical availability.

### Temporal Validation Status

| Classification | Definitions |
| --- | --- |
| requires_observation_lineage | 4487 |
| current_game_exclusion_unverified | 2349 |
| excluded_non_candidate | 460 |

### Physical Column Resolved

| Classification | Definitions |
| --- | --- |
| True | 6836 |
| False | 460 |

### Forbidden Direct Source

| Classification | Definitions |
| --- | --- |
| False | 7296 |

### Lagged Source Indicated

| Classification | Definitions |
| --- | --- |
| True | 4487 |
| False | 2809 |

### Lineage Verified

| Classification | Definitions |
| --- | --- |
| False | 7296 |

### Source Completion Verified

| Classification | Definitions |
| --- | --- |
| False | 7296 |

### Source Publication Verified

| Classification | Definitions |
| --- | --- |
| False | 7296 |

## Expanded 2026 feature blocks

| Feature block | Definitions per position |
| --- | --- |
| Player | 2217 |
| Participation | 599 |
| Defense | 1380 |
| Environment | 2296 |
| Defense coverage | 0 |
| Defense front | 0 |
| Defense explosive | 192 |
| Defense situational | 1296 |
| Total | 7980 |

## Position-specific feature coverage

| Position | Player-game records | Observed definitions | Entirely missing definitions | Reconstructed definitions |
| --- | --- | --- | --- | --- |
| QB | 490 | 7681 | 299 | 22 |
| RB | 1254 | 7715 | 265 | 29 |
| WR | 1921 | 7732 | 248 | 22 |
| TE | 1060 | 7618 | 362 | 22 |

## Research dataset targets

| Position | Selected outcome targets |
| --- | --- |
| QB | Passing yards, passing TDs, rushing yards |
| RB | Rushing yards, receiving yards, receptions, rushing TDs |
| WR | Receiving yards, receptions, receiving TDs |
| TE | Receiving yards, receptions, receiving TDs |

## Chronological research partitions

| Partition | Weeks | Player-game records |
| --- | --- | --- |
| Initial history | 1-4 | 1453 |
| Development | 5-9 | 1622 |
| Validation | 10-12 | 977 |
| Reserved evaluation | 13-14 | 673 |

## Feature governance


- Preserve identity keys separately from statistical inputs.
- Preserve outcome labels separately from candidate features.
- Do not include current-game outcomes in historical inputs.
- Do not infer publication availability from game ordering.
- Do not use sportsbook prices, spreads, totals or vegas_wp
  as model inputs.
- Keep missing and quarantined features explicitly identified.
- Do not change eligibility flags without separate review.
- Fit future preprocessing only within authorized development
  partitions.
- Reserved evaluation data must not guide model selection.

The reserved partition designation does not independently
establish that its outcomes have never been inspected.


## Known limitations


- Historical source publication timestamps remain unverified.
- Historical game completion timestamps remain unverified.
- The reference cutoff is 60 minutes before kickoff.
- A reference cutoff does not prove historical source availability.
- Independent reconstruction validates only the selected 95
  position-specific feature definitions.
- The complete expanded feature matrix has not received independent
  temporal equivalence validation.
- 5,952 position-feature definitions lack matching temporal catalog
  entries and remain quarantined.
- These consist of 192 explosive-defense and 1,296 situational-defense
  definitions per position.
- Advanced defensive coverage and front feature blocks are unavailable
  in the current expanded 2026 exports.
- Actual route participation and other unavailable observations must
  not be fabricated or replaced with misleading zero values.
- Historical player-game selection introduces participant-selection
  bias because actual participants are identified retrospectively.
- The 2026 research sample is small relative to the number of
  candidate feature definitions.
- No feature is approved for model training or pregame prediction.
- Historical reconstruction is not a calibrated predictive model.
- The earlier database fingerprint discrepancy was not independently
  resolved through complete original row-value equivalence.
- Manual website acceptance remains outstanding.


