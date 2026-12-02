# Changelog

## [1.0.0] - 2026-12-01
### Added
- Organized Google Earth Engine extraction scripts under `gee/` (`chirps/`, `landsat_8_9/`, `soil_topography/`).
- Preserved unmodified woreda-level environmental exports in `data/raw/` (`chirps/`, `climate/`, `landsat_8_9/`, `soil_topography/`) with SHA-256 verification in `data/metadata/checksums.sha256`.
- Added metadata tables (`data_dictionary.csv`, `source_metadata.csv`, `temporal_coverage.csv`, `administrative_units.csv`) and CSA integration specification (`data/future_csa_integration/`).
- Implemented modular reproducible pipeline under `scripts/` (`preprocessing/`, `validation/`, `integration/`, and `run_pipeline.py`).
- Added automated validation and integrity tests under `tests/test_pipeline_outputs.py`.
- Generated inventory, data quality, geographic, temporal, missingness, nitrogen unit audit, feature-selection, ML-readiness, and validation reports in `reports/` plus diagnostic plots in `figures/`.
- Added documentation under `docs/` (`methodology.md`, `geographic_scope.md`, `data_quality.md`, `feature_engineering.md`, `limitations.md`, `reproducibility.md`, `modeling_feature_selection.md`, `historical_boundary_reconciliation.md`), `LICENSE`, and `CITATION.cff`.
