# Phase 24 dataset-specific temporal validation architecture

## Purpose

The system maintains separate validation layers so unresolved features in the global
inventory cannot silently enter a research dataset or receive training approval.

## Layer A: global feature inventory

The central feature registry and temporal catalog continue to audit every registered
feature. Global statuses remain:

- approved
- eligible
- unresolved
- rejected
- excluded non-candidate

The global inventory is not marked fully resolved while unresolved features remain.

## Layer B: feature-level validation

Every candidate feature must independently satisfy:

- physical source resolution
- valid source identifiers
- valid join keys
- documented transformation
- target-game exclusion
- future-game exclusion
- observation lineage
- source version evidence
- source completion evidence
- source publication evidence
- schedule publication evidence
- temporal invariance

No formal allowlist entry is created by numerical reconstruction or invariance alone.

## Layer C: dataset-level validation

Each research dataset must declare and validate:

- dataset identifier
- immutable dataset fingerprint
- exact feature manifest
- record count
- duplicate-key count
- source versions
- prediction cutoff
- target columns
- predictor columns
- predictor/target isolation

The dataset validator rejects unregistered features, duplicate keys, target/predictor
overlap, unresolved features, rejected features, and missing manifests.

## Implementation

The implementation is in `dataset_temporal_validation.py`. It does not modify the
formal approved feature registry or training authorization gate.
