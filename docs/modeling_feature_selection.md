# Modeling Feature Selection & Climate-Source Overlap Guide

**Principle:** The canonical dataset (`data/processed/monthly/oromia_environmental_monthly.csv`, 137 columns) preserves **all validated environmental variables** without deleting overlapping climate products or correlated features. Feature selection is an **experimental modeling decision**, documented here separately from data engineering.

---

## 1. Overlapping Physical Variable Groups

| Physical Variable | Preserved Columns in Master Dataset | Initial Primary Candidate | Comparative / Sensitivity Strategy |
|---|---|---|---|
| **Precipitation** | `chirps_total_mm`, `tc_pr_mm`, `era5_precip_mm` | `chirps_total_mm` (5.57 km, daily-derived) | Compare against `tc_pr_mm` ($r = 0.890$); treat `era5_precip_mm` cautiously due to highland wet bias (>800 mm in 168 rows) |
| **Temperature** | `tc_tmmn_c`, `tc_tmmx_c`, `tc_tmean_c`, `tc_diurnal_temp_range_c` vs. `era5_t2m_mean_c`, `era5_t2m_min_c`, `era5_t2m_max_c`, `era5_diurnal_temp_range_c` | `tc_tmean_c`, `tc_tmmn_c`, `tc_tmmx_c` (4.64 km) | Test `era5_t2m_*` (11.13 km, $r = 0.94$ with TerraClimate, ~0.5 °C cooler on average) in ablation experiments |
| **Potential ET** | `tc_pet_mm` vs. `era5_pev_mm` | `tc_pet_mm` | **Do not combine or average.** `era5_pev_mm` exceeds 400 mm/month in 2,815 rows (6.72%) due to documented ECMWF vegetation issues; test only in sensitivity runs |
| **Wind Speed** | `tc_vs_ms` vs. `era5_wind_speed_ms`, `era5_u10_ms`, `era5_v10_ms`, `era5_wind_dir_deg` | `tc_vs_ms` | `era5_wind_speed_ms` is resultant wind from monthly-mean `u10`/`v10` (lower magnitude, $r = 0.47$); compare in experiments |
| **Solar Radiation** | `tc_srad_wm2` vs. `era5_ssrd_wm2` | `tc_srad_wm2` or `era5_ssrd_wm2` ($r = 0.82$) | Both in `W/m²` monthly mean; compare both in feature ablation |

---

## 2. Other Redundant / Hierarchical Feature Groups

- **Topography (Whole-Woreda vs. Cropland-Weighted):** Prefer `*_crop_mean` (`elevation_crop_mean`, `slope_crop_mean`, `northness_crop_mean`, `eastness_crop_mean`) and elevation shares (`elev_*_crop_share`) for crop modeling; exclude circular `aspect_*` (`0–360°`) in favor of `northness`/`eastness`.
- **SoilGrids Depths (4 layers vs. 0–30 cm):** Either use the thickness-weighted `*_0_30cm_*` topsoil summaries + `cn_ratio_0_30cm` for low-sample-size models, or include `0–5`, `5–15`, `15–30`, `30–60` cm separately for regularized/tree models.
- **SoilGrids vs. iSDAsoil:** Both are retained without overwriting each other (SoilGrids provides SOC, pH, texture, N, CEC, BDOD; iSDAsoil provides extractable P, K, Zn, S).
- **Identifiers & Quality Flags:** `adm3_pcode`, `adm2_pcode` are grouping/CV keys only (**never** numeric predictors). `low_crop_flag`, `small_area_flag`, `landsat_low_coverage_flag`, `era5_pev_extreme_flag` are for sensitivity filtering.
