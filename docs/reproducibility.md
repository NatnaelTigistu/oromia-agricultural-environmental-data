# Reproducibility Guide

## 1. Environment Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Verify Raw Data Integrity

```bash
(cd data/raw && sha256sum -c ../metadata/checksums.sha256)
```

## 3. Run the Full Pipeline

```bash
python scripts/run_pipeline.py
```

This executes steps `01` through `08` in order, reading unmodified CSVs from `data/raw/` and writing:
- Intermediate cleaned/engineered tables to `data/intermediate/`
- Processed outputs to `data/processed/monthly/`, `data/processed/static/`, and `data/processed/integrated/`
- Reports to `reports/` and diagnostic plots to `figures/`

## 4. Run Automated Validation Tests

```bash
python -m unittest discover -s tests -v
```

## 5. Rebuild Static Soil & Topography Tables from Partitioned Exports (Optional)

```bash
python scripts/preprocessing/build_soil_topography_static.py
```
