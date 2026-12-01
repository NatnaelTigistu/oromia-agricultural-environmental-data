# Initial Data Quality & Profiling Report

Generated automatically by `scripts/02_profile_data.py` on unmodified `data/original/` files.

## 1. Key Findings & Issue Classification

### Confirmed Errors (in raw/uncorrected columns)
- **SoilGrids Raw Nitrogen (`nitrogen_*_gkg`):** Raw exported SoilGrids nitrogen is ~10x too high (median 33.97 g/kg at 0-5 cm, yielding C:N ~1.24). Confirmed in `final/validation_report.md` (2026-11-29). The corrected columns `nitrogen_*_gkg_corrected` (`raw / 10`, C:N ~12.4) are present and must be used exclusively.

### Suspected Errors / Low-Trust Variables
- **ERA5-Land Potential Evaporation (`era5_pev_mm`):** Exceeds 400 mm/month in 2,815 rows (6.72%) across 75 woredas, reaching up to 1,139.4 mm/month. Documented ECMWF vegetation-related issue; `tc_pet_mm` is preferred.
- **ERA5-Land Precipitation (`era5_precip_mm`):** Exceeds 800 mm/month in 168 rows across 27 highland woredas (max 1,936.5 mm/month). Retained only as QC comparison; CHIRPS is primary rainfall.
- **ERA5-Land Min Dewpoint (`era5_td2m_min_c`):** Reaches -23.52 degC; plausibility unverified.

### Missing Information (Legitimate / Sensor-Limited)
- **Landsat 8/9 Vegetation Indices (`ndvi_*`, `evi_*`, `ndmi_mean`, `mean_valid_obs_per_pixel`):** Exactly 1,527 woreda-months (3.65%) are missing (`NaN`) where `valid_pixel_fraction == 0` (primarily heavy *Kiremt* cloud cover in Jul–Aug). Never zero-fill.

### Valid but Unusual Observations
- **Small Urban Woredas (`small_area_flag`, 11 woredas < 15 km²):** Down to 3.03 km² (Deder town, Bedesa town); coarser grids (CHIRPS 5.6 km, TerraClimate 4.6 km, ERA5-Land 11.1 km, SoilGrids 250 m) overlap neighboring pixels.
- **Low-Cropland Woredas (`low_crop_flag`, 26 woredas < 5% cropland):** Mostly pastoral/agro-pastoral woredas where cropland-weighted soil/topo/Landsat averages come from very small areas.
- **SOC Depth Inversion (3 woredas):** `ET041014`, `ET042106`, `ET042104` have slightly higher SOC at 15–30 cm than 5–15 cm.

### Methodological Limitations
- **No CSA Crop Yield Data Yet:** Yield target is not present in workspace; environmental dataset cannot yet be joined to crop-season yield records.
- **Static 2021 Cropland Mask:** ESA WorldCover v200 (2021) is applied across 2015–2024.
- **Copernicus GLO-30 DSM:** Elevation represents surface (canopy/buildings), not bare-earth DTM.

---

## 2. Descriptive Statistics by Dataset

### 2.1 `chirps` (41,880 rows)

| Column | Count | Mean | Std | Min | 25% | Median | 75% | Max | Constant? | Zeros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `year` | 41,880 | 2020 | 2.872 | 2015 | 2017 | 2020 | 2022 | 2024 | No | 0 |
| `month` | 41,880 | 6.5 | 3.452 | 1 | 3.75 | 6.5 | 9.25 | 12 | No | 0 |
| `n_days_in_month` | 41,880 | 30.44 | 0.8041 | 28 | 30 | 31 | 31 | 31 | No | 0 |
| `total_mm` | 41,880 | 102.7 | 100.6 | 0 | 18.56 | 69.16 | 159.8 | 608.3 | No | 728 |
| `mean_mm_day` | 41,880 | 3.361 | 3.279 | 0 | 0.618 | 2.275 | 5.234 | 20.28 | No | 728 |
| `rainy_days` | 41,880 | 7.362 | 6.345 | 0 | 2.139 | 4.699 | 11.87 | 27.93 | No | 732 |
| `max_daily_mm` | 41,880 | 23.14 | 15.62 | 0 | 9.529 | 22.58 | 33.13 | 163.7 | No | 728 |
| `sd_daily_mm` | 41,880 | 5.759 | 3.922 | 0 | 2.181 | 5.669 | 8.485 | 32.59 | No | 728 |
| `max5day_mm` | 41,880 | 45.18 | 33.12 | 0 | 14.37 | 42.94 | 68.97 | 246.5 | No | 564 |
| `max_dry_spell_days` | 41,880 | 13.56 | 7.398 | 1 | 7.225 | 13.2 | 18.74 | 31 | No | 0 |
| `rain_thresh_mm` | 41,880 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | Yes | 0 |
| `window_days` | 41,880 | 5 | 0 | 5 | 5 | 5 | 5 | 5 | Yes | 0 |
| `chirps_scale_m` | 41,880 | 5566 | 0 | 5566 | 5566 | 5566 | 5566 | 5566 | Yes | 0 |

### 2.2 `terraclimate` (41,880 rows)

| Column | Count | Mean | Std | Min | 25% | Median | 75% | Max | Constant? | Zeros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `year` | 41,880 | 2020 | 2.872 | 2015 | 2017 | 2020 | 2022 | 2024 | No | 0 |
| `month` | 41,880 | 6.5 | 3.452 | 1 | 3.75 | 6.5 | 9.25 | 12 | No | 0 |
| `tc_tmmn_c` | 41,880 | 12.28 | 2.924 | 1.23 | 10.3 | 12.51 | 14.23 | 22.71 | No | 0 |
| `tc_tmmx_c` | 41,880 | 26.43 | 3.242 | 15.18 | 24.25 | 26.41 | 28.64 | 38.23 | No | 0 |
| `tc_tmean_c` | 41,880 | 19.36 | 2.842 | 9.345 | 17.43 | 19.45 | 21.21 | 30.08 | No | 0 |
| `tc_aet_mm` | 41,880 | 68.62 | 38.87 | 0 | 31.48 | 78.06 | 101.6 | 162.8 | No | 1 |
| `tc_pet_mm` | 41,880 | 121.9 | 19.77 | 65.95 | 108.8 | 120.8 | 134.1 | 214.8 | No | 0 |
| `tc_def_mm` | 41,880 | 53.29 | 50.09 | 0 | 0.02815 | 44.25 | 98.48 | 203.4 | No | 10,150 |
| `tc_soil_mm` | 41,880 | 70.92 | 72.53 | 0.4 | 16.12 | 39.99 | 100.9 | 343.4 | No | 0 |
| `tc_vpd_kpa` | 41,880 | 1.063 | 0.4632 | 0.06545 | 0.6917 | 1.026 | 1.347 | 3.69 | No | 0 |
| `tc_vap_kpa` | 41,880 | 1.466 | 0.3111 | 0.5412 | 1.244 | 1.466 | 1.706 | 2.472 | No | 0 |
| `tc_vs_ms` | 41,880 | 1.635 | 0.4571 | 0.2357 | 1.329 | 1.557 | 1.863 | 5.975 | No | 0 |
| `tc_srad_wm2` | 41,880 | 227.5 | 28.86 | 111.6 | 212.3 | 231.6 | 246.3 | 307.2 | No | 0 |
| `tc_pdsi` | 41,880 | -1.249 | 2.644 | -9.526 | -3.02 | -1.604 | 0.7739 | 7.977 | No | 4 |
| `tc_pr_mm` | 41,880 | 95.35 | 94.54 | 0 | 14.57 | 64.47 | 152.1 | 501 | No | 1,164 |
| `centroid_fallback` | 41,880 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | Yes | 41,880 |

### 2.3 `era5land` (41,880 rows)

| Column | Count | Mean | Std | Min | 25% | Median | 75% | Max | Constant? | Zeros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `year` | 41,880 | 2020 | 2.872 | 2015 | 2017 | 2020 | 2022 | 2024 | No | 0 |
| `month` | 41,880 | 6.5 | 3.452 | 1 | 3.75 | 6.5 | 9.25 | 12 | No | 0 |
| `era5_t2m_mean_c` | 41,880 | 18.84 | 3.27 | 10.08 | 16.57 | 18.78 | 21.01 | 29.52 | No | 0 |
| `era5_t2m_min_c` | 41,880 | 11.85 | 3.348 | -0.7705 | 9.517 | 12.11 | 14.21 | 22.28 | No | 0 |
| `era5_t2m_max_c` | 41,880 | 26.47 | 3.711 | 15.48 | 23.88 | 26.33 | 29.05 | 38.45 | No | 0 |
| `era5_td2m_mean_c` | 41,880 | 10.67 | 4.107 | -5.942 | 7.823 | 11.4 | 13.88 | 19.45 | No | 0 |
| `era5_td2m_min_c` | 41,880 | 3.599 | 6.956 | -23.52 | -1.472 | 4.634 | 9.345 | 16.52 | No | 0 |
| `era5_td2m_max_c` | 41,880 | 16.06 | 2.668 | 3.593 | 14.65 | 16.5 | 18.03 | 22.72 | No | 0 |
| `era5_rh_pct` | 41,880 | 61.87 | 17.82 | 18.31 | 47.03 | 62.6 | 78.19 | 93.16 | No | 0 |
| `era5_u10_ms` | 41,880 | -0.3737 | 0.8421 | -4.56 | -0.8116 | -0.2263 | 0.1364 | 3.218 | No | 0 |
| `era5_v10_ms` | 41,880 | 0.2115 | 0.828 | -4.596 | -0.1567 | 0.1339 | 0.4279 | 5.135 | No | 0 |
| `era5_wind_speed_ms` | 41,880 | 0.9699 | 0.816 | 0.01893 | 0.3766 | 0.6946 | 1.344 | 5.568 | No | 0 |
| `era5_surface_pressure_kpa` | 41,880 | 81.27 | 3.945 | 70.73 | 78.31 | 81.87 | 83.67 | 91.18 | No | 0 |
| `era5_ssrd_wm2` | 41,880 | 232.9 | 31.07 | 98.1 | 214.1 | 235.8 | 254.2 | 307.8 | No | 0 |
| `era5_pev_mm` | 41,880 | 236.9 | 114.3 | 86.3 | 170.6 | 210.4 | 264.1 | 1139 | No | 0 |
| `era5_precip_mm` | 41,880 | 134.3 | 154.4 | 0.01979 | 14.31 | 77.53 | 212.3 | 1936 | No | 0 |
| `era5_wind_dir_deg` | 41,880 | 150.5 | 82.64 | 0.001608 | 85.68 | 135.8 | 207.8 | 360 | No | 0 |
| `centroid_fallback` | 41,880 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | Yes | 41,880 |

### 2.4 `landsat` (41,880 rows)

| Column | Count | Mean | Std | Min | 25% | Median | 75% | Max | Constant? | Zeros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `area_km2` | 41,880 | 929.5 | 1105 | 3.031 | 390.8 | 635.9 | 1106 | 9094 | No | 0 |
| `year` | 41,880 | 2020 | 2.872 | 2015 | 2017 | 2020 | 2022 | 2024 | No | 0 |
| `month` | 41,880 | 6.5 | 3.452 | 1 | 3.75 | 6.5 | 9.25 | 12 | No | 0 |
| `n_images_total` | 41,880 | 55.43 | 20.49 | 19 | 42 | 47 | 79 | 100 | No | 0 |
| `n_images_l9` | 41,880 | 13.18 | 19.62 | 0 | 0 | 0 | 38 | 50 | No | 28,618 |
| `ndvi_mean` | 40,353 | 0.4843 | 0.1705 | 0.139 | 0.3316 | 0.4675 | 0.6334 | 0.9003 | No | 0 |
| `ndvi_median` | 40,353 | 0.4816 | 0.1831 | 0.1295 | 0.3145 | 0.459 | 0.6464 | 0.8966 | No | 0 |
| `ndvi_max_mean` | 40,353 | 0.4999 | 0.1708 | 0.139 | 0.3472 | 0.4898 | 0.6518 | 0.9003 | No | 0 |
| `evi_mean` | 40,353 | 0.3015 | 0.1299 | 0.07494 | 0.1895 | 0.2708 | 0.3995 | 0.8249 | No | 0 |
| `evi_median` | 40,353 | 0.2956 | 0.1358 | 0.07494 | 0.1777 | 0.2598 | 0.3965 | 0.8522 | No | 0 |
| `ndmi_mean` | 40,353 | 0.08145 | 0.1521 | -0.2705 | -0.04856 | 0.05404 | 0.2141 | 0.7606 | No | 0 |
| `valid_pixel_fraction` | 41,880 | 0.7634 | 0.3243 | 0 | 0.5979 | 0.9558 | 1 | 1 | No | 1,527 |
| `mean_valid_obs_per_pixel` | 40,353 | 2.072 | 1.221 | 1 | 1.173 | 1.745 | 2.494 | 11.9 | No | 0 |
| `scale_m` | 41,880 | 30 | 0 | 30 | 30 | 30 | 30 | 30 | Yes | 0 |

### 2.5 `soil_topo_isda` (349 rows)

| Column | Count | Mean | Std | Min | 25% | Median | 75% | Max | Constant? | Zeros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `area_km2` | 349 | 929.5 | 1106 | 3.031 | 390.8 | 635.9 | 1106 | 9094 | No | 0 |
| `cropland_fraction` | 349 | 0.3925 | 0.2514 | 9.33e-06 | 0.1791 | 0.3815 | 0.5822 | 0.9814 | No | 0 |
| `elevation_mean` | 349 | 1924 | 445.5 | 919.9 | 1648 | 1836 | 2257 | 3295 | No | 0 |
| `elevation_stdDev` | 349 | 230.4 | 135.6 | 2.279 | 137.8 | 212.7 | 323.1 | 674.5 | No | 0 |
| `slope_mean` | 349 | 8.865 | 3.857 | 0.6349 | 6.035 | 8.93 | 11.73 | 19.6 | No | 0 |
| `slope_stdDev` | 349 | 7.049 | 2.415 | 0.5323 | 5.701 | 6.994 | 8.616 | 15.82 | No | 0 |
| `aspect_mean` | 349 | 201.1 | 104.6 | 0.1317 | 110.3 | 232.4 | 292.3 | 359.7 | No | 0 |
| `northness_mean` | 349 | -0.01574 | 0.1678 | -0.6816 | -0.1062 | -0.03377 | 0.07516 | 0.7676 | No | 0 |
| `eastness_mean` | 349 | 0.01058 | 0.1491 | -0.5782 | -0.05993 | 0.005788 | 0.08066 | 0.5455 | No | 0 |
| `elevation_crop_mean` | 349 | 1964 | 415.8 | 955 | 1663 | 1888 | 2297 | 3075 | No | 0 |
| `slope_crop_mean` | 349 | 5.652 | 2.592 | 0.484 | 3.572 | 5.721 | 7.595 | 13.55 | No | 0 |
| `aspect_crop_mean` | 349 | 218.2 | 108.8 | 1.262 | 125.9 | 262.6 | 305.6 | 358 | No | 0 |
| `northness_crop_mean` | 349 | -0.04935 | 0.1978 | -0.7325 | -0.1733 | -0.06781 | 0.06927 | 0.6892 | No | 0 |
| `eastness_crop_mean` | 349 | 0.04409 | 0.1789 | -0.6357 | -0.05026 | 0.05693 | 0.1429 | 0.5498 | No | 0 |
| `elev_lt1500_crop_share` | 349 | 0.1631 | 0.2754 | 0 | 0 | 0.01122 | 0.2208 | 1 | No | 138 |
| `elev_1500_2300_crop_share` | 349 | 0.5699 | 0.3647 | 0 | 0.2476 | 0.6454 | 0.9359 | 1 | No | 28 |
| `elev_gte2300_crop_share` | 349 | 0.267 | 0.3673 | 0 | 0 | 0.02865 | 0.521 | 1 | No | 120 |
| `soc_0_5cm_gkg` | 349 | 41.58 | 9.799 | 17.09 | 34.05 | 40.95 | 48.52 | 65.9 | No | 0 |
| `soc_5_15cm_gkg` | 349 | 27.13 | 6.141 | 11.19 | 22.65 | 27.18 | 32.03 | 40.52 | No | 0 |
| `soc_15_30cm_gkg` | 349 | 19.73 | 4.014 | 8.83 | 17.15 | 19.99 | 22.52 | 30.98 | No | 0 |
| `soc_30_60cm_gkg` | 349 | 13.72 | 2.315 | 6.729 | 12.24 | 14.1 | 15.29 | 21.14 | No | 0 |
| `phh2o_0_5cm_ph` | 349 | 6.373 | 0.6052 | 5.346 | 5.786 | 6.349 | 6.817 | 8.055 | No | 0 |
| `phh2o_5_15cm_ph` | 349 | 6.375 | 0.623 | 5.34 | 5.77 | 6.353 | 6.825 | 8.099 | No | 0 |
| `phh2o_15_30cm_ph` | 349 | 6.387 | 0.6402 | 5.339 | 5.764 | 6.379 | 6.856 | 8.127 | No | 0 |
| `phh2o_30_60cm_ph` | 349 | 6.451 | 0.6868 | 5.332 | 5.764 | 6.465 | 7.005 | 8.55 | No | 0 |
| `clay_0_5cm_pct` | 349 | 37.08 | 5.061 | 21.65 | 34.13 | 37.5 | 40.64 | 49.2 | No | 0 |
| `clay_5_15cm_pct` | 349 | 38.16 | 5.811 | 22.09 | 34.5 | 37.82 | 42.56 | 53.05 | No | 0 |
| `clay_15_30cm_pct` | 349 | 41.91 | 6.019 | 21.52 | 38.33 | 41.94 | 45.43 | 56.07 | No | 0 |
| `clay_30_60cm_pct` | 349 | 47 | 7.45 | 21.99 | 42.77 | 47.81 | 52.44 | 64.09 | No | 0 |
| `sand_0_5cm_pct` | 349 | 29.76 | 8.146 | 11.64 | 24.22 | 29.1 | 33.5 | 57.76 | No | 0 |
| `sand_5_15cm_pct` | 349 | 29.34 | 8.53 | 10.28 | 23.75 | 28.91 | 33.4 | 57.74 | No | 0 |
| `sand_15_30cm_pct` | 349 | 27.52 | 8.43 | 9.607 | 21.98 | 27.36 | 31.46 | 56.72 | No | 0 |
| `sand_30_60cm_pct` | 349 | 24.91 | 8.533 | 8.059 | 18.69 | 23.65 | 28.89 | 55.34 | No | 0 |
| `silt_0_5cm_pct` | 349 | 33.15 | 5.003 | 16.44 | 30.69 | 33.61 | 36.06 | 48.79 | No | 0 |
| `silt_5_15cm_pct` | 349 | 32.5 | 4.74 | 15.79 | 30.33 | 32.98 | 35.44 | 47.13 | No | 0 |
| `silt_15_30cm_pct` | 349 | 30.56 | 4.282 | 15.39 | 28.83 | 30.83 | 33.09 | 43.66 | No | 0 |
| `silt_30_60cm_pct` | 349 | 28.09 | 4.235 | 14.39 | 25.74 | 27.92 | 30.52 | 40.73 | No | 0 |
| `nitrogen_0_5cm_gkg` | 349 | 33.12 | 8.008 | 12.61 | 27.74 | 33.97 | 38.4 | 50.99 | No | 0 |
| `nitrogen_5_15cm_gkg` | 349 | 22.16 | 5.864 | 9.101 | 17.68 | 21.41 | 26.03 | 36.97 | No | 0 |
| `nitrogen_15_30cm_gkg` | 349 | 17.61 | 4.165 | 7.728 | 14.44 | 17.25 | 20.71 | 28.14 | No | 0 |
| `nitrogen_30_60cm_gkg` | 349 | 12.78 | 2.785 | 5.425 | 10.71 | 12.29 | 14.97 | 19.27 | No | 0 |
| `cec_0_5cm_cmolckg` | 349 | 33.59 | 6.442 | 23.44 | 27.71 | 33.05 | 38.94 | 56.49 | No | 0 |
| `cec_5_15cm_cmolckg` | 349 | 33.6 | 6.898 | 22.67 | 27.13 | 33.28 | 39.33 | 57.34 | No | 0 |
| `cec_15_30cm_cmolckg` | 349 | 33.22 | 7.172 | 21.26 | 26.33 | 33.03 | 38.96 | 57.16 | No | 0 |
| `cec_30_60cm_cmolckg` | 349 | 33.04 | 7.535 | 20.58 | 25.6 | 32.93 | 39.1 | 57.32 | No | 0 |
| `bdod_0_5cm_kgdm3` | 349 | 1.172 | 0.08398 | 0.9913 | 1.1 | 1.17 | 1.242 | 1.349 | No | 0 |
| `bdod_5_15cm_kgdm3` | 349 | 1.187 | 0.08359 | 1.03 | 1.114 | 1.191 | 1.257 | 1.368 | No | 0 |
| `bdod_15_30cm_kgdm3` | 349 | 1.215 | 0.08117 | 1.068 | 1.141 | 1.218 | 1.286 | 1.391 | No | 0 |
| `bdod_30_60cm_kgdm3` | 349 | 1.237 | 0.07989 | 1.101 | 1.169 | 1.229 | 1.301 | 1.436 | No | 0 |
| `nitrogen_0_5cm_gkg_corrected` | 349 | 3.312 | 0.8008 | 1.261 | 2.774 | 3.397 | 3.84 | 5.099 | No | 0 |
| `nitrogen_5_15cm_gkg_corrected` | 349 | 2.216 | 0.5864 | 0.9101 | 1.768 | 2.141 | 2.603 | 3.697 | No | 0 |
| `nitrogen_15_30cm_gkg_corrected` | 349 | 1.761 | 0.4165 | 0.7728 | 1.444 | 1.725 | 2.071 | 2.814 | No | 0 |
| `nitrogen_30_60cm_gkg_corrected` | 349 | 1.278 | 0.2785 | 0.5425 | 1.071 | 1.229 | 1.497 | 1.927 | No | 0 |
| `soil_valid_fraction` | 349 | 0.9973 | 0.009434 | 0.9095 | 0.9989 | 1 | 1 | 1 | No | 0 |
| `topo_scale_m` | 349 | 30 | 0 | 30 | 30 | 30 | 30 | 30 | Yes | 0 |
| `soil_scale_m` | 349 | 250 | 0 | 250 | 250 | 250 | 250 | 250 | Yes | 0 |
| `isda_p_0_20cm_ppm` | 349 | 11.73 | 2.215 | 6.715 | 10.26 | 11.87 | 12.99 | 19.79 | No | 0 |
| `isda_p_20_50cm_ppm` | 349 | 9.977 | 2.179 | 5.374 | 8.523 | 10.07 | 11.32 | 18.27 | No | 0 |
| `isda_k_0_20cm_ppm` | 349 | 250 | 66.44 | 134.9 | 202.4 | 235.2 | 278.6 | 613.3 | No | 0 |
| `isda_k_20_50cm_ppm` | 349 | 209.8 | 72.76 | 98.71 | 152.6 | 195 | 246.6 | 572.8 | No | 0 |
| `isda_zn_0_20cm_ppm` | 349 | 1.858 | 0.6399 | 0.7302 | 1.383 | 1.749 | 2.305 | 4.856 | No | 0 |
| `isda_zn_20_50cm_ppm` | 349 | 1.427 | 0.5001 | 0.526 | 1.082 | 1.379 | 1.763 | 3.419 | No | 0 |
| `isda_s_0_20cm_ppm` | 349 | 7.98 | 3.648 | 4.491 | 6.268 | 6.93 | 7.732 | 26.41 | No | 0 |
| `isda_s_20_50cm_ppm` | 349 | 4.858 | 2.316 | 2.935 | 3.792 | 4.242 | 4.71 | 16.85 | No | 0 |
| `isda_valid_fraction` | 349 | 0.9999 | 0.0004608 | 0.9938 | 1 | 1 | 1 | 1 | No | 0 |
