# Feature Engineering

All engineered features are computed in [`scripts/preprocessing/06_engineer_features.py`](../scripts/preprocessing/06_engineer_features.py) without collapsing monthly granularity or fabricating missing values.

## 1. Monthly Engineered Features
- `tc_diurnal_temp_range_c` = `tc_tmmx_c - tc_tmmn_c`
- `era5_diurnal_temp_range_c` = `era5_t2m_max_c - era5_t2m_min_c`
- `chirps_rain_intensity_mm_day` = `chirps_total_mm / chirps_rainy_days` when `chirps_rainy_days >= 0.5`, else `NaN` (12.24% missing in dry months)
- `chirps_monthly_anomaly_mm` = departure from 2015–2024 woreda calendar-month mean rainfall
- `chirps_monthly_z_anomaly` = standardized departure (`z`-score) from 2015–2024 woreda calendar-month rainfall
- `landsat_l9_active_flag` = `1` if `landsat_n_images_l9 > 0` else `0`
- `landsat_ndvi_spread` = `landsat_ndvi_max_mean - landsat_ndvi_mean`

## 2. Static 0–30 cm Topsoil Features (Thickness-Weighted)
Depth layers `0–5 cm` (weight `5/30`), `5–15 cm` (weight `10/30`), and `15–30 cm` (weight `15/30`) are combined for:
- `soc_0_30cm_gkg`, `phh2o_0_30cm_ph`, `clay_0_30cm_pct`, `sand_0_30cm_pct`, `silt_0_30cm_pct`, `nitrogen_0_30cm_gkg` (using corrected N), `cec_0_30cm_cmolckg`, `bdod_0_30cm_kgdm3`
- `cn_ratio_0_30cm` = `soc_0_30cm_gkg / nitrogen_0_30cm_gkg`

See [`reports/feature_selection_report.md`](../reports/feature_selection_report.md) for full details.
