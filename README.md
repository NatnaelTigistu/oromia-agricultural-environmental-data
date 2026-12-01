# Oromia Agricultural Environmental Data (2015–2024)

**Woreda-level multi-source environmental dataset and reproducible preprocessing pipeline for crop-yield research in Oromia Regional State, Ethiopia.**

[![License: MIT (Code)](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)

---

## 1. Research Purpose

This repository provides a structured, validated, and reproducible environmental data foundation for **machine-learning-based crop-yield prediction in Oromia, Ethiopia**, targeting **maize, wheat, and teff**.

> **Important Distinction:** This repository currently contains **environmental predictors only** (rainfall, climate, satellite vegetation, soil, and topography). Official **Central Statistical Agency (CSA) / Ethiopian Statistical Service (ESS)** crop-yield records are **not** included and will be integrated in a subsequent phase (see [`data/future_csa_integration/`](data/future_csa_integration/)).

---

## 2. Geographic Scope & Administrative Boundaries

- **Study Region:** Oromia Regional State, Ethiopia (`adm1_name = "Oromia"`, `adm1_pcode = "ET04"`).
- **Administrative Units:** **349 woredas (`adm3_pcode`)** across **22 zones (`adm2_name`)**.
- **Boundary Asset:** `projects/ethiopia-crop-yield-research/assets/eth_admin3` (HDX / UN OCHA Ethiopia COD-AB v04, valid `2025-01-01`; 18 `Contested` features excluded).
- **Canonical Woreda Table:** [`data/metadata/administrative_units.csv`](data/metadata/administrative_units.csv).

---

## 3. Time Period & Intended Crops

- **Planned & Actual Time Coverage:** **January 2015 – December 2024** (`120` consecutive calendar months; `41,880` woreda-month rows) for all dynamic datasets, plus static soil and topography (`349` woredas).
- **Target Crops (Future CSA Integration):** **Maize**, **Wheat**, and **Teff**.

---

## 4. Dataset Inventory

| Category | Source Dataset & Provider | Raw File (`data/raw/`) | Actual Coverage | Spatial Resolution | Temporal Resolution | Missingness / Key Caveats |
|---|---|---|---|---|---|---|
| **Rainfall** | **CHIRPS Daily v2.0** (UCSB CHG) | [`chirps/chirps_monthly_woreda_2015_2024.csv`](data/raw/chirps/chirps_monthly_woreda_2015_2024.csv) | 2015-01 to 2024-12 (120 mos) | ~5.57 km (`5566 m`) | Monthly (from daily) | 0% missing; `max_dry_spell_days` cut at month boundaries |
| **Climate (1)** | **TerraClimate** (Univ. of Idaho) | [`climate/terraclimate_woreda_monthly_2015_2024.csv`](data/raw/climate/terraclimate_woreda_monthly_2015_2024.csv) | 2015-01 to 2024-12 (120 mos) | ~4.64 km (`1/24°`) | Monthly | 0% missing; `tc_pr_mm` is QC-only |
| **Climate (2)** | **ERA5-Land Monthly** (ECMWF / C3S) | [`climate/era5land_woreda_monthly_2015_2024.csv`](data/raw/climate/era5land_woreda_monthly_2015_2024.csv) | 2015-01 to 2024-12 (120 mos) | ~11.13 km (`0.1°`) | Monthly | 0% missing; `era5_pev_mm` >400 mm in 6.7% of rows (flagged); `era5_precip_mm` QC-only |
| **Vegetation** | **Landsat 8 & 9 C2 L2** (USGS / NASA) | [`landsat_8_9/landsat_monthly_woreda_2015_2024.csv`](data/raw/landsat_8_9/landsat_monthly_woreda_2015_2024.csv) | 2015-01 to 2024-12 (120 mos) | 30 m (cropland-masked) | Monthly | 3.65% (1,527 rows) `NaN` from cloud cover (17.05% Jul, 11.09% Aug); L9 from late 2021 |
| **Soil & Topo** | **Copernicus DEM GLO-30**, **SoilGrids 250 m v2.0**, **iSDAsoil 30 m**, **ESA WorldCover v200** | [`soil_topography/soil_topography_isda_woreda_static.csv`](data/raw/soil_topography/soil_topography_isda_woreda_static.csv) | Static (2021 cropland mask) | 30 m (DEM/iSDA), 250 m (SoilGrids), 10 m (WorldCover) | Static | 0% missing; GLO-30 is DSM; SoilGrids N corrected `/10`; 26 woredas `<5%` cropland |

Full column-level metadata (171 raw and processed columns) is in [`data/metadata/data_dictionary.csv`](data/metadata/data_dictionary.csv).

---

## 5. Repository Organization

```text
oromia-agricultural-environmental-data/
├── README.md
├── LICENSE
├── CITATION.cff
├── CHANGELOG.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── README.md
│   ├── raw/                     # Unmodified GEE exports (chirps, climate, landsat_8_9, soil_topography)
│   ├── processed/               # Pipeline outputs (static/ tracked; monthly/ & integrated/ generated locally)
│   ├── metadata/                # data_dictionary.csv, source_metadata.csv, temporal_coverage.csv, administrative_units.csv, checksums.sha256
│   └── future_csa_integration/  # Schema & join spec for future CSA yield records
├── gee/                         # Original Google Earth Engine extraction scripts (CHIRPS, Landsat 8/9, Soil/Topo)
├── scripts/
│   ├── paths.py                 # Shared relative paths & logging
│   ├── run_pipeline.py          # End-to-end runner (steps 01–08)
│   ├── preprocessing/           # 01_inventory.py, 02_profile_data.py, 03_clean_sources.py, 06_engineer_features.py, build_soil_topography_static.py
│   ├── validation/              # 04_validate_geography.py, 05_validate_temporal_coverage.py, 08_validate_outputs.py
│   └── integration/             # 07_integrate_environmental_data.py, 09_csa_integration.py
├── docs/                        # methodology.md, geographic_scope.md, data_quality.md, feature_engineering.md, limitations.md, reproducibility.md
├── reports/                     # data_inventory.md, validation_report.md, ml_readiness_assessment.md, etc.
├── figures/                     # Diagnostic plots generated by 08_validate_outputs.py
└── tests/                       # Automated integrity & validation tests
```

> **Note on Large Generated Files:** `data/processed/monthly/oromia_environmental_monthly.csv` (~39.4 MiB) and `data/processed/integrated/oromia_environmental_integrated.csv` (~89.2 MiB) are excluded from Git via `.gitignore` and can be regenerated locally in under 1 minute using `python scripts/run_pipeline.py`.

---

## 6. Quickstart: Installation & Reproducibility

```bash
git clone https://github.com/NatnaelTigistu/oromia-agricultural-environmental-data.git
cd oromia-agricultural-environmental-data

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 1. Verify raw data checksums
(cd data/raw && sha256sum -c ../metadata/checksums.sha256)

# 2. Run the full preprocessing, feature engineering, integration, and validation pipeline
python scripts/run_pipeline.py

# 3. Run automated tests
python -m unittest discover -s tests -v
```

---

## 7. Data Limitations

Key limitations are documented in [`docs/limitations.md`](docs/limitations.md) and [`reports/ml_readiness_assessment.md`](reports/ml_readiness_assessment.md), including:
- CSA crop-yield targets are not yet available (dataset is **ready for CSA integration**, **not yet ready for yield model training**).
- Cloud-induced Landsat missingness peaks in July–August (main *Meher* season).
- Static 2021 WorldCover cropland mask does not separate individual crop types.
- TerraClimate/ERA5-Land and iSDAsoil GEE extraction scripts were run externally and are not included in [`gee/`](gee/).

---

## 8. Licensing, Attribution & Citation

- **Code & Documentation:** MIT License ([`LICENSE`](LICENSE)).
- **Third-Party Environmental Data:** Subject to upstream provider licenses (CC BY 4.0 for SoilGrids, iSDAsoil, ESA WorldCover; CC0 1.0 for TerraClimate; Copernicus Licences for ERA5-Land and GLO-30; Public Domain for CHIRPS and USGS Landsat; CC BY-IGO for OCHA COD-AB v04). See [`LICENSE`](LICENSE) and [`data/metadata/source_metadata.csv`](data/metadata/source_metadata.csv).
- **Citation:** See [`CITATION.cff`](CITATION.cff) for repository citation metadata, and cite all primary data providers listed in [`data/metadata/source_metadata.csv`](data/metadata/source_metadata.csv).
