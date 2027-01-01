# Player prediction operational status

The player prediction dashboard is integrated as a research-only interface.

## Current status

- No training dataset has formal approval.
- No statistical model is trained or validated.
- No prediction interval or calibration claim is available.
- The dashboard does not display fabricated statistical projections.
- Historical player performance and matchup information remains available as
  descriptive research.

## Reproduction commands

Run the application:

```powershell
python -m streamlit run app.py --server.port 8501
```

Run the Phase 24 temporal suite:

```powershell
python -m pytest -q tests/test_phase24a_temporal_validation.py tests/test_phase24b_independent_temporal.py tests/test_phase24d_staging_validation.py tests/test_dataset_temporal_validation.py
```

Run the complete test suite:

```powershell
python -m pytest -q tests
```

## Remaining evidence

Formal approval requires authenticated source publication, game completion,
historical schedule publication, source versions, and exact observation
lineage. The model training and prediction gates remain disabled.
