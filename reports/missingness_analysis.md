# Missingness Semantics & Analysis Report

**Dataset:** `data/processed/monthly/oromia_environmental_monthly.csv` (41,880 rows × 137 columns)  
**Static Reference:** `data/processed/static/oromia_soil_topography_static.csv` (349 rows × 76 columns)  

---

## 1. Zero-Missingness Variables

The following sources have **0 missing values (0.00%)** across all 41,880 woreda-month records and 349 woredas:
- **Administrative & Calendar Keys:** `adm3_pcode`, `adm3_name`, `adm2_pcode`, `adm2_name`, `adm1_pcode`, `adm1_name`, `year`, `month`, `n_days_in_month`
- **CHIRPS Source Variables:** `chirps_total_mm`, `chirps_mean_mm_day`, `chirps_rainy_days`, `chirps_max_daily_mm`, `chirps_sd_daily_mm`, `chirps_max5day_mm`, `chirps_max_dry_spell_days`, `chirps_monthly_anomaly_mm`, `chirps_monthly_z_anomaly`
- **TerraClimate (all 14 cols) & ERA5-Land (all 18 cols)**
- **Static Topography, SoilGrids 250 m, iSDAsoil 30 m, and Derived 0–30 cm Topsoil (all 70 static feature cols)**

---

## 2. Structural & Sensor-Limited Missingness (Preserved, Never Zero-Filled)

### A. Landsat 8/9 Vegetation Indices (`landsat_obs_status`)
All 6 vegetation index columns (`landsat_ndvi_mean`, `landsat_ndvi_median`, `landsat_ndvi_max_mean`, `landsat_evi_mean`, `landsat_evi_median`, `landsat_ndmi_mean`) plus `landsat_mean_valid_obs_per_pixel` are missing in **1,527 rows (3.65%)**.

| `landsat_obs_status` | Condition | Rows | % of Panel | Interpretation |
|---|---|---:|---:|---|
| `valid_adequate` | `valid_pixel_fraction >= 0.25` | 36,645 | 87.50% | Adequate cloud-free cropland coverage |
| `valid_low_coverage` | `0 < valid_pixel_fraction < 0.25` | 3,708 | 8.85% | Valid but sparse cloud-free pixels; test sensitivity |
| `cloud_masked_unavailable` | `valid_pixel_fraction == 0` | 1,527 | 3.65% | **Unavailable due to cloud cover** (17.05% in Jul, 11.09% in Aug); vegetation was **not** zero |
| `missing_source_data` | `valid_pixel_fraction` is NaN | 0 | 0.00% | None observed |

### B. CHIRPS Rain Intensity (`chirps_rain_intensity_status`)
`chirps_rain_intensity_mm_day` (`chirps_total_mm / chirps_rainy_days`) is missing in **1,412 rows (3.37%)**. These are **not** ordinary missing observations:

| `chirps_rain_intensity_status` | Condition | Rows | % of Panel | Interpretation |
|---|---|---:|---:|---|
| `valid` | `chirps_rainy_days >= 0.5` | 40,468 | 96.63% | Reliable monthly rain intensity (mm/rainy day) |
| `no_rainy_days` | `chirps_rainy_days == 0` | 732 | 1.75% | **Mathematically undefined (`0/0`)** in completely dry months |
| `trace_rainfall` | `0 < chirps_rainy_days < 0.5` | 680 | 1.62% | **Suppressed** (max `total_mm = 3.05 mm`) to avoid unstable division |
| `missing_source_data` | Source column is NaN | 0 | 0.00% | None observed |

---

## 3. Modeling Implications

1. **Never zero-fill Landsat vegetation indices:** A cloud-masked July observation in a highland woreda represents peak vegetative growth hidden by clouds, not barren ground.
2. **Training-fold-only imputation:** Any imputation (median, KNN, or seasonal interpolation) must be fitted **strictly inside training folds** after CSA yield joins.
3. **Separate status indicators:** Tree-based models can handle `NaN` natively (e.g., `HistGradientBoosting`, `XGBoost`), while linear models should pair imputed `chirps_rain_intensity_mm_day` with `chirps_rain_intensity_status` or omit intensity in favor of `chirps_max_daily_mm`.
