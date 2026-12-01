# Feature Selection & Engineering Report

Generated automatically by `scripts/06_engineer_features.py`.

## 1. Feature Categories Summary
- **Retained Source Features:** All physically valid CHIRPS, TerraClimate, ERA5-Land, Landsat 8/9, Copernicus DEM, SoilGrids 250 m (using corrected nitrogen), and iSDAsoil 30 m variables.
- **Excluded Features:**
  - `nitrogen_0_5cm_gkg`, `nitrogen_5_15cm_gkg`, `nitrogen_15_30cm_gkg`, `nitrogen_30_60cm_gkg` (raw SoilGrids exports): **Excluded** due to confirmed 10× scale error; replaced by `nitrogen_*_gkg_corrected` (renamed cleanly to `nitrogen_*_gkg` in processed outputs).
  - Constant provenance/metadata columns (`rain_thresh_mm`, `window_days`, `chirps_scale_m`, `centroid_fallback`, `scale_m`, `crop_only`, `topo_scale_m`, `soil_scale_m`, `script_version`, `isda_source`, `isda_weighting`): **Excluded** from analytical tables (documented in metadata).
- **Flagged Low-Trust / QC-Only Features (Retained with Flags for Sensitivity Analysis):**
  - `tc_pr_mm`, `era5_precip_mm`: QC-only precipitation (CHIRPS is primary).
  - `era5_pev_mm`: Known vegetation-related overestimation (>400 mm in 6.7% of rows); `tc_pet_mm` is primary PET.
  - `era5_wind_speed_ms`, `era5_wind_dir_deg`: Resultant wind from monthly-mean components; `tc_vs_ms` is primary wind speed.
  - `aspect_mean`, `aspect_crop_mean`: Circular degrees (0–360); prefer `northness_*` and `eastness_*` for linear/tree models.
- **Deferred Features (Not Yet Created):**
  - Crop-season aggregates (e.g., *Meher* June–September rainfall, peak NDVI, GDD): **Deferred** until CSA yield data and crop-specific calendars are obtained.

## 2. Derived Features Added

| Feature | Grain | Formula | Scientific Relevance |
|---|---|---|---|
| `tc_diurnal_temp_range_c` | Monthly | `tc_tmmx_c - tc_tmmn_c` | Diurnal temperature amplitude affecting crop respiration and heat stress |
| `era5_diurnal_temp_range_c` | Monthly | `era5_t2m_max_c - era5_t2m_min_c` | Secondary diurnal temperature range from ERA5-Land |
| `chirps_rain_intensity_mm_day` | Monthly | `chirps_total_mm / chirps_rainy_days` (if `rainy_days >= 0.5`) | Distinguishes heavy downpours from well-distributed rain |
| `chirps_monthly_anomaly_mm` | Monthly | `chirps_total_mm - mean_2015_2024(woreda, month)` | Moisture surplus/deficit relative to 10-year local monthly climatology |
| `chirps_monthly_z_anomaly` | Monthly | `(chirps_total_mm - mean) / std` | Standardized rainfall anomaly (SPI-like monthly index) |
| `landsat_l9_active_flag` | Monthly | `landsat_n_images_l9 > 0` | Tracks Landsat 9 availability (late 2021 onward) |
| `landsat_ndvi_spread` | Monthly | `landsat_ndvi_max_mean - landsat_ndvi_mean` | Within-month greenness range / peak-to-mean contrast |
| `*_0_30cm_*` (8 soil props) | Static | `(5*v_0_5 + 10*v_5_15 + 15*v_15_30) / 30` | Thickness-weighted 0–30 cm topsoil root-zone summary |
| `cn_ratio_0_30cm` | Static | `soc_0_30cm_gkg / nitrogen_0_30cm_gkg` | Topsoil carbon-to-nitrogen ratio (organic matter quality) |