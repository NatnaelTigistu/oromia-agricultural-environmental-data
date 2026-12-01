# Methodology

## 1. Research Objective
Build a reproducible, woreda-level (`adm3_pcode`) environmental dataset for **Oromia Regional State, Ethiopia (`ET04`)** spanning **2015–2024** to support machine-learning-based crop-yield prediction for **maize, wheat, and teff** once official CSA / Ethiopian Statistical Service (ESS) yield records are integrated.

## 2. Extraction & Aggregation Overview
1. **CHIRPS Rainfall (`gee/chirps/chirps_v1.0_monthly_rainfall.js`):** Daily precipitation (`UCSB-CHG/CHIRPS/DAILY`, ~5.57 km) aggregated per calendar month (`total_mm`, `mean_mm_day`, `rainy_days >= 1 mm`, `max_daily_mm`, `sd_daily_mm`, `max5day_mm`, `max_dry_spell_days`), then spatially averaged per woreda.
2. **Climate (`data/raw/climate/`):** TerraClimate (~4.64 km) and ERA5-Land Monthly Aggregated (~11.13 km) extracted at woreda level for temperature, evapotranspiration, water deficit, vapor pressure, solar radiation, wind, surface pressure, and precipitation (QC-only).
3. **Landsat 8/9 Vegetation (`gee/landsat_8_9/landsat_v1.0_monthly_vegetation.js`):** USGS Landsat 8 & 9 C2 L2 (30 m) cloud/saturation-masked (`QA_PIXEL` bits 0–5 == 0, `QA_RADSAT == 0`, reflectance in 0–1) and restricted to ESA WorldCover v200 cropland (`class 40 >= 50%` of 30 m pixel), aggregated to monthly pixel-median NDVI/EVI/NDMI and pixel-max NDVI, then spatially reduced per woreda.
4. **Soil & Topography (`gee/soil_topography/soil_topography_v3.0_static.js` & `scripts/preprocessing/build_soil_topography_static.py`):** Copernicus DEM GLO-30 (30 m) whole-woreda and cropland-weighted terrain metrics; SoilGrids 250 m v2.0 across 4 depths (`0–5`, `5–15`, `15–30`, `30–60` cm) cropland-weighted using ESA WorldCover v200; combined with iSDAsoil 30 m extractable nutrients (P, K, Zn, S at `0–20` and `20–50` cm).

## 3. Pipeline Stages
- `01_inventory.py` → Inventories raw files, schemas, and sizes (`reports/data_inventory.md`).
- `02_profile_data.py` → Profiles missingness, duplicates, and outliers (`reports/data_quality_report.md`).
- `04_validate_geography.py` → Verifies 349 Oromia woredas and builds canonical `administrative_units.csv`.
- `05_validate_temporal_coverage.py` → Verifies 2015–2024 monthly panel completeness (`reports/temporal_coverage_report.md`).
- `03_clean_sources.py` → Standardizes keys, preserves Landsat missingness (`NaN`), drops constant metadata, and applies SoilGrids N `/10` correction.
- `06_engineer_features.py` → Computes diurnal temperature range, rain intensity, rainfall anomalies, Landsat L9/spread features, and 0–30 cm topsoil averages.
- `07_integrate_environmental_data.py` → Produces Monthly (`41,880 × 65`), Static (`349 × 76`), and Integrated (`41,880 × 135`) datasets.
- `08_validate_outputs.py` → Runs automated checks (`PASS`/`WARNING`/`FAIL`) and writes `reports/validation_report.md`, `reports/ml_readiness_assessment.md`, and `figures/`.
