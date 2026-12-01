# Initial Data Inventory Report

Generated automatically by `scripts/01_inventory.py` from unmodified files in `data/original/`.

## 1. High-Level Dataset Summary

| Dataset | Filename | Format | Rows | Cols | Exact Dup Rows | Key Dup Rows | Admin Units | Years | Months |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| CHIRPS Monthly Rainfall | `data/raw/chirps/chirps_monthly_woreda_2015_2024.csv` | CSV | 41,880 | 20 | 0 | 0 | 349 | 2015–2024 (10 yrs) | 1–12 (12 mos) |
| TerraClimate Monthly Climate | `data/raw/climate/terraclimate_woreda_monthly_2015_2024.csv` | CSV | 41,880 | 20 | 0 | 0 | 349 | 2015–2024 (10 yrs) | 1–12 (12 mos) |
| ERA5-Land Monthly Climate | `data/raw/climate/era5land_woreda_monthly_2015_2024.csv` | CSV | 41,880 | 22 | 0 | 0 | 349 | 2015–2024 (10 yrs) | 1–12 (12 mos) |
| Landsat 8/9 Monthly Vegetation | `data/raw/landsat_8_9/landsat_monthly_woreda_2015_2024.csv` | CSV | 41,880 | 22 | 0 | 0 | 349 | 2015–2024 (10 yrs) | 1–12 (12 mos) |
| Soil & Topography Static (Combined with iSDAsoil) | `data/raw/soil_topography/soil_topography_isda_woreda_static.csv` | CSV | 349 | 76 | 0 | 0 | 349 | Static | N/A |

---

## 2.1 CHIRPS Monthly Rainfall

- **File:** `data/raw/chirps/chirps_monthly_woreda_2015_2024.csv` (8.72 MB)
- **Likely Source:** UCSB CHIRPS Daily v2.0 (UCSB-CHG/CHIRPS/DAILY via GEE)
- **Spatial Resolution:** ~5.57 km (0.05 deg, 5566 m)
- **Temporal Resolution:** Monthly (aggregated from daily)
- **Row Grain:** 1 row per administrative unit (adm3_pcode) x year x month
- **Dimensions:** 41,880 rows × 20 columns
- **Exact Duplicate Rows:** 0
- **Primary Key Duplicate Rows (adm3_pcode, year, month):** 0

| # | Column | Dtype | Missing | Missing % | Unique | Min | Max |
|---:|---|---|---:|---:|---:|---|---|
| 1 | `adm3_pcode` | `str` | 0 | 0.00% | 349 | - | - |
| 2 | `adm3_name` | `str` | 0 | 0.00% | 349 | - | - |
| 3 | `adm2_name` | `str` | 0 | 0.00% | 22 | - | - |
| 4 | `adm2_pcode` | `str` | 0 | 0.00% | 22 | - | - |
| 5 | `adm1_name` | `str` | 0 | 0.00% | 1 | - | - |
| 6 | `adm1_pcode` | `str` | 0 | 0.00% | 1 | - | - |
| 7 | `year` | `int64` | 0 | 0.00% | 10 | 2015 | 2024 |
| 8 | `month` | `int64` | 0 | 0.00% | 12 | 1 | 12 |
| 9 | `n_days_in_month` | `int64` | 0 | 0.00% | 4 | 28 | 31 |
| 10 | `total_mm` | `float64` | 0 | 0.00% | 41,153 | 0 | 608.3 |
| 11 | `mean_mm_day` | `float64` | 0 | 0.00% | 41,153 | 0 | 20.28 |
| 12 | `rainy_days` | `float64` | 0 | 0.00% | 37,342 | 0 | 27.93 |
| 13 | `max_daily_mm` | `float64` | 0 | 0.00% | 41,153 | 0 | 163.7 |
| 14 | `sd_daily_mm` | `float64` | 0 | 0.00% | 41,153 | 0 | 32.59 |
| 15 | `max5day_mm` | `float64` | 0 | 0.00% | 41,243 | 0 | 246.5 |
| 16 | `max_dry_spell_days` | `float64` | 0 | 0.00% | 37,623 | 1 | 31 |
| 17 | `rain_thresh_mm` | `int64` | 0 | 0.00% | 1 | 1 | 1 |
| 18 | `window_days` | `int64` | 0 | 0.00% | 1 | 5 | 5 |
| 19 | `chirps_scale_m` | `int64` | 0 | 0.00% | 1 | 5566 | 5566 |
| 20 | `script_version` | `str` | 0 | 0.00% | 1 | - | - |

## 2.2 TerraClimate Monthly Climate

- **File:** `data/raw/climate/terraclimate_woreda_monthly_2015_2024.csv` (11.22 MB)
- **Likely Source:** IDAHO_EPSCOR/TERRACLIMATE (via GEE)
- **Spatial Resolution:** ~4.64 km (1/24 deg, 4638.3 m)
- **Temporal Resolution:** Monthly
- **Row Grain:** 1 row per administrative unit (admin_code) x year x month
- **Dimensions:** 41,880 rows × 20 columns
- **Exact Duplicate Rows:** 0
- **Primary Key Duplicate Rows (admin_code, year, month):** 0

| # | Column | Dtype | Missing | Missing % | Unique | Min | Max |
|---:|---|---|---:|---:|---:|---|---|
| 1 | `admin_code` | `str` | 0 | 0.00% | 349 | - | - |
| 2 | `admin_name` | `str` | 0 | 0.00% | 349 | - | - |
| 3 | `zone_name` | `str` | 0 | 0.00% | 22 | - | - |
| 4 | `region_name` | `str` | 0 | 0.00% | 1 | - | - |
| 5 | `year` | `int64` | 0 | 0.00% | 10 | 2015 | 2024 |
| 6 | `month` | `int64` | 0 | 0.00% | 12 | 1 | 12 |
| 7 | `tc_tmmn_c` | `float64` | 0 | 0.00% | 41,229 | 1.23 | 22.71 |
| 8 | `tc_tmmx_c` | `float64` | 0 | 0.00% | 41,284 | 15.18 | 38.23 |
| 9 | `tc_tmean_c` | `float64` | 0 | 0.00% | 41,527 | 9.345 | 30.08 |
| 10 | `tc_aet_mm` | `float64` | 0 | 0.00% | 41,811 | 0 | 162.8 |
| 11 | `tc_pet_mm` | `float64` | 0 | 0.00% | 41,772 | 65.95 | 214.8 |
| 12 | `tc_def_mm` | `float64` | 0 | 0.00% | 31,706 | 0 | 203.4 |
| 13 | `tc_soil_mm` | `float64` | 0 | 0.00% | 35,588 | 0.4 | 343.4 |
| 14 | `tc_vpd_kpa` | `float64` | 0 | 0.00% | 41,510 | 0.06545 | 3.69 |
| 15 | `tc_vap_kpa` | `float64` | 0 | 0.00% | 41,766 | 0.5412 | 2.472 |
| 16 | `tc_vs_ms` | `float64` | 0 | 0.00% | 39,687 | 0.2357 | 5.975 |
| 17 | `tc_srad_wm2` | `float64` | 0 | 0.00% | 41,800 | 111.6 | 307.2 |
| 18 | `tc_pdsi` | `float64` | 0 | 0.00% | 41,464 | -9.526 | 7.977 |
| 19 | `tc_pr_mm` | `float64` | 0 | 0.00% | 39,649 | 0 | 501 |
| 20 | `centroid_fallback` | `int64` | 0 | 0.00% | 1 | 0 | 0 |

## 2.3 ERA5-Land Monthly Climate

- **File:** `data/raw/climate/era5land_woreda_monthly_2015_2024.csv` (12.94 MB)
- **Likely Source:** ECMWF/ERA5_LAND/MONTHLY_AGGR (via GEE)
- **Spatial Resolution:** ~11.13 km (0.1 deg, 11132 m)
- **Temporal Resolution:** Monthly
- **Row Grain:** 1 row per administrative unit (admin_code) x year x month
- **Dimensions:** 41,880 rows × 22 columns
- **Exact Duplicate Rows:** 0
- **Primary Key Duplicate Rows (admin_code, year, month):** 0

| # | Column | Dtype | Missing | Missing % | Unique | Min | Max |
|---:|---|---|---:|---:|---:|---|---|
| 1 | `admin_code` | `str` | 0 | 0.00% | 349 | - | - |
| 2 | `admin_name` | `str` | 0 | 0.00% | 349 | - | - |
| 3 | `zone_name` | `str` | 0 | 0.00% | 22 | - | - |
| 4 | `region_name` | `str` | 0 | 0.00% | 1 | - | - |
| 5 | `year` | `int64` | 0 | 0.00% | 10 | 2015 | 2024 |
| 6 | `month` | `int64` | 0 | 0.00% | 12 | 1 | 12 |
| 7 | `era5_t2m_mean_c` | `float64` | 0 | 0.00% | 41,880 | 10.08 | 29.52 |
| 8 | `era5_t2m_min_c` | `float64` | 0 | 0.00% | 41,878 | -0.7705 | 22.28 |
| 9 | `era5_t2m_max_c` | `float64` | 0 | 0.00% | 41,878 | 15.48 | 38.45 |
| 10 | `era5_td2m_mean_c` | `float64` | 0 | 0.00% | 41,880 | -5.942 | 19.45 |
| 11 | `era5_td2m_min_c` | `float64` | 0 | 0.00% | 41,878 | -23.52 | 16.52 |
| 12 | `era5_td2m_max_c` | `float64` | 0 | 0.00% | 41,877 | 3.593 | 22.72 |
| 13 | `era5_rh_pct` | `float64` | 0 | 0.00% | 41,880 | 18.31 | 93.16 |
| 14 | `era5_u10_ms` | `float64` | 0 | 0.00% | 41,880 | -4.56 | 3.218 |
| 15 | `era5_v10_ms` | `float64` | 0 | 0.00% | 41,880 | -4.596 | 5.135 |
| 16 | `era5_wind_speed_ms` | `float64` | 0 | 0.00% | 41,880 | 0.01893 | 5.568 |
| 17 | `era5_surface_pressure_kpa` | `float64` | 0 | 0.00% | 41,880 | 70.73 | 91.18 |
| 18 | `era5_ssrd_wm2` | `float64` | 0 | 0.00% | 41,880 | 98.1 | 307.8 |
| 19 | `era5_pev_mm` | `float64` | 0 | 0.00% | 41,880 | 86.3 | 1139 |
| 20 | `era5_precip_mm` | `float64` | 0 | 0.00% | 41,855 | 0.01979 | 1936 |
| 21 | `era5_wind_dir_deg` | `float64` | 0 | 0.00% | 41,880 | 0.001608 | 360 |
| 22 | `centroid_fallback` | `int64` | 0 | 0.00% | 1 | 0 | 0 |

## 2.4 Landsat 8/9 Monthly Vegetation

- **File:** `data/raw/landsat_8_9/landsat_monthly_woreda_2015_2024.csv` (10.31 MB)
- **Likely Source:** USGS Landsat 8 & 9 Collection 2 Level 2 (LC08/C02/T1_L2, LC09/C02/T1_L2 via GEE)
- **Spatial Resolution:** 30 m (cropland-masked using ESA WorldCover v200 class 40)
- **Temporal Resolution:** Monthly
- **Row Grain:** 1 row per administrative unit (adm3_pcode) x year x month
- **Dimensions:** 41,880 rows × 22 columns
- **Exact Duplicate Rows:** 0
- **Primary Key Duplicate Rows (adm3_pcode, year, month):** 0

| # | Column | Dtype | Missing | Missing % | Unique | Min | Max |
|---:|---|---|---:|---:|---:|---|---|
| 1 | `adm3_pcode` | `str` | 0 | 0.00% | 349 | - | - |
| 2 | `adm3_name` | `str` | 0 | 0.00% | 349 | - | - |
| 3 | `adm2_name` | `str` | 0 | 0.00% | 22 | - | - |
| 4 | `adm2_pcode` | `str` | 0 | 0.00% | 22 | - | - |
| 5 | `adm1_name` | `str` | 0 | 0.00% | 1 | - | - |
| 6 | `adm1_pcode` | `str` | 0 | 0.00% | 1 | - | - |
| 7 | `area_km2` | `float64` | 0 | 0.00% | 349 | 3.031 | 9094 |
| 8 | `year` | `int64` | 0 | 0.00% | 10 | 2015 | 2024 |
| 9 | `month` | `int64` | 0 | 0.00% | 12 | 1 | 12 |
| 10 | `n_images_total` | `int64` | 0 | 0.00% | 65 | 19 | 100 |
| 11 | `n_images_l9` | `int64` | 0 | 0.00% | 25 | 0 | 50 |
| 12 | `ndvi_mean` | `float64` | 1,527 | 3.65% | 40,353 | 0.139 | 0.9003 |
| 13 | `ndvi_median` | `float64` | 1,527 | 3.65% | 40,353 | 0.1295 | 0.8966 |
| 14 | `ndvi_max_mean` | `float64` | 1,527 | 3.65% | 40,353 | 0.139 | 0.9003 |
| 15 | `evi_mean` | `float64` | 1,527 | 3.65% | 40,353 | 0.07494 | 0.8249 |
| 16 | `evi_median` | `float64` | 1,527 | 3.65% | 40,353 | 0.07494 | 0.8522 |
| 17 | `ndmi_mean` | `float64` | 1,527 | 3.65% | 40,353 | -0.2705 | 0.7606 |
| 18 | `valid_pixel_fraction` | `float64` | 0 | 0.00% | 28,325 | 0 | 1 |
| 19 | `mean_valid_obs_per_pixel` | `float64` | 1,527 | 3.65% | 35,024 | 1 | 11.9 |
| 20 | `scale_m` | `int64` | 0 | 0.00% | 1 | 30 | 30 |
| 21 | `crop_only` | `bool` | 0 | 0.00% | 1 | - | - |
| 22 | `script_version` | `str` | 0 | 0.00% | 1 | - | - |

## 2.5 Soil & Topography Static (Combined with iSDAsoil)

- **File:** `data/raw/soil_topography/soil_topography_isda_woreda_static.csv` (0.43 MB)
- **Likely Source:** Copernicus DEM GLO-30 (30 m), SoilGrids 250 m v2.0, iSDAsoil 30 m, ESA WorldCover v200 (10 m)
- **Spatial Resolution:** 30 m (DEM, iSDAsoil), 250 m (SoilGrids), 10 m (WorldCover cropland mask)
- **Temporal Resolution:** Static (time-invariant)
- **Row Grain:** 1 row per administrative unit (adm3_pcode)
- **Dimensions:** 349 rows × 76 columns
- **Exact Duplicate Rows:** 0
- **Primary Key Duplicate Rows (adm3_pcode):** 0

| # | Column | Dtype | Missing | Missing % | Unique | Min | Max |
|---:|---|---|---:|---:|---:|---|---|
| 1 | `adm3_pcode` | `str` | 0 | 0.00% | 349 | - | - |
| 2 | `adm3_name` | `str` | 0 | 0.00% | 349 | - | - |
| 3 | `adm2_name` | `str` | 0 | 0.00% | 22 | - | - |
| 4 | `adm2_pcode` | `str` | 0 | 0.00% | 22 | - | - |
| 5 | `adm1_name` | `str` | 0 | 0.00% | 1 | - | - |
| 6 | `adm1_pcode` | `str` | 0 | 0.00% | 1 | - | - |
| 7 | `area_km2` | `float64` | 0 | 0.00% | 349 | 3.031 | 9094 |
| 8 | `cropland_fraction` | `float64` | 0 | 0.00% | 349 | 9.33e-06 | 0.9814 |
| 9 | `elevation_mean` | `float64` | 0 | 0.00% | 349 | 919.9 | 3295 |
| 10 | `elevation_stdDev` | `float64` | 0 | 0.00% | 349 | 2.279 | 674.5 |
| 11 | `slope_mean` | `float64` | 0 | 0.00% | 349 | 0.6349 | 19.6 |
| 12 | `slope_stdDev` | `float64` | 0 | 0.00% | 349 | 0.5323 | 15.82 |
| 13 | `aspect_mean` | `float64` | 0 | 0.00% | 349 | 0.1317 | 359.7 |
| 14 | `northness_mean` | `float64` | 0 | 0.00% | 349 | -0.6816 | 0.7676 |
| 15 | `eastness_mean` | `float64` | 0 | 0.00% | 349 | -0.5782 | 0.5455 |
| 16 | `elevation_crop_mean` | `float64` | 0 | 0.00% | 349 | 955 | 3075 |
| 17 | `slope_crop_mean` | `float64` | 0 | 0.00% | 349 | 0.484 | 13.55 |
| 18 | `aspect_crop_mean` | `float64` | 0 | 0.00% | 349 | 1.262 | 358 |
| 19 | `northness_crop_mean` | `float64` | 0 | 0.00% | 349 | -0.7325 | 0.6892 |
| 20 | `eastness_crop_mean` | `float64` | 0 | 0.00% | 349 | -0.6357 | 0.5498 |
| 21 | `elev_lt1500_crop_share` | `float64` | 0 | 0.00% | 209 | 0 | 1 |
| 22 | `elev_1500_2300_crop_share` | `float64` | 0 | 0.00% | 289 | 0 | 1 |
| 23 | `elev_gte2300_crop_share` | `float64` | 0 | 0.00% | 207 | 0 | 1 |
| 24 | `soc_0_5cm_gkg` | `float64` | 0 | 0.00% | 349 | 17.09 | 65.9 |
| 25 | `soc_5_15cm_gkg` | `float64` | 0 | 0.00% | 349 | 11.19 | 40.52 |
| 26 | `soc_15_30cm_gkg` | `float64` | 0 | 0.00% | 349 | 8.83 | 30.98 |
| 27 | `soc_30_60cm_gkg` | `float64` | 0 | 0.00% | 349 | 6.729 | 21.14 |
| 28 | `phh2o_0_5cm_ph` | `float64` | 0 | 0.00% | 349 | 5.346 | 8.055 |
| 29 | `phh2o_5_15cm_ph` | `float64` | 0 | 0.00% | 349 | 5.34 | 8.099 |
| 30 | `phh2o_15_30cm_ph` | `float64` | 0 | 0.00% | 349 | 5.339 | 8.127 |
| 31 | `phh2o_30_60cm_ph` | `float64` | 0 | 0.00% | 349 | 5.332 | 8.55 |
| 32 | `clay_0_5cm_pct` | `float64` | 0 | 0.00% | 349 | 21.65 | 49.2 |
| 33 | `clay_5_15cm_pct` | `float64` | 0 | 0.00% | 349 | 22.09 | 53.05 |
| 34 | `clay_15_30cm_pct` | `float64` | 0 | 0.00% | 349 | 21.52 | 56.07 |
| 35 | `clay_30_60cm_pct` | `float64` | 0 | 0.00% | 349 | 21.99 | 64.09 |
| 36 | `sand_0_5cm_pct` | `float64` | 0 | 0.00% | 349 | 11.64 | 57.76 |
| 37 | `sand_5_15cm_pct` | `float64` | 0 | 0.00% | 349 | 10.28 | 57.74 |
| 38 | `sand_15_30cm_pct` | `float64` | 0 | 0.00% | 349 | 9.607 | 56.72 |
| 39 | `sand_30_60cm_pct` | `float64` | 0 | 0.00% | 349 | 8.059 | 55.34 |
| 40 | `silt_0_5cm_pct` | `float64` | 0 | 0.00% | 349 | 16.44 | 48.79 |
| 41 | `silt_5_15cm_pct` | `float64` | 0 | 0.00% | 349 | 15.79 | 47.13 |
| 42 | `silt_15_30cm_pct` | `float64` | 0 | 0.00% | 349 | 15.39 | 43.66 |
| 43 | `silt_30_60cm_pct` | `float64` | 0 | 0.00% | 349 | 14.39 | 40.73 |
| 44 | `nitrogen_0_5cm_gkg` | `float64` | 0 | 0.00% | 349 | 12.61 | 50.99 |
| 45 | `nitrogen_5_15cm_gkg` | `float64` | 0 | 0.00% | 349 | 9.101 | 36.97 |
| 46 | `nitrogen_15_30cm_gkg` | `float64` | 0 | 0.00% | 349 | 7.728 | 28.14 |
| 47 | `nitrogen_30_60cm_gkg` | `float64` | 0 | 0.00% | 349 | 5.425 | 19.27 |
| 48 | `cec_0_5cm_cmolckg` | `float64` | 0 | 0.00% | 349 | 23.44 | 56.49 |
| 49 | `cec_5_15cm_cmolckg` | `float64` | 0 | 0.00% | 349 | 22.67 | 57.34 |
| 50 | `cec_15_30cm_cmolckg` | `float64` | 0 | 0.00% | 349 | 21.26 | 57.16 |
| 51 | `cec_30_60cm_cmolckg` | `float64` | 0 | 0.00% | 349 | 20.58 | 57.32 |
| 52 | `bdod_0_5cm_kgdm3` | `float64` | 0 | 0.00% | 349 | 0.9913 | 1.349 |
| 53 | `bdod_5_15cm_kgdm3` | `float64` | 0 | 0.00% | 349 | 1.03 | 1.368 |
| 54 | `bdod_15_30cm_kgdm3` | `float64` | 0 | 0.00% | 349 | 1.068 | 1.391 |
| 55 | `bdod_30_60cm_kgdm3` | `float64` | 0 | 0.00% | 349 | 1.101 | 1.436 |
| 56 | `nitrogen_0_5cm_gkg_corrected` | `float64` | 0 | 0.00% | 349 | 1.261 | 5.099 |
| 57 | `nitrogen_5_15cm_gkg_corrected` | `float64` | 0 | 0.00% | 349 | 0.9101 | 3.697 |
| 58 | `nitrogen_15_30cm_gkg_corrected` | `float64` | 0 | 0.00% | 349 | 0.7728 | 2.814 |
| 59 | `nitrogen_30_60cm_gkg_corrected` | `float64` | 0 | 0.00% | 349 | 0.5425 | 1.927 |
| 60 | `soil_valid_fraction` | `float64` | 0 | 0.00% | 215 | 0.9095 | 1 |
| 61 | `low_crop_flag` | `bool` | 0 | 0.00% | 2 | - | - |
| 62 | `small_area_flag` | `bool` | 0 | 0.00% | 2 | - | - |
| 63 | `topo_scale_m` | `int64` | 0 | 0.00% | 1 | 30 | 30 |
| 64 | `soil_scale_m` | `int64` | 0 | 0.00% | 1 | 250 | 250 |
| 65 | `script_version` | `str` | 0 | 0.00% | 1 | - | - |
| 66 | `isda_p_0_20cm_ppm` | `float64` | 0 | 0.00% | 349 | 6.715 | 19.79 |
| 67 | `isda_p_20_50cm_ppm` | `float64` | 0 | 0.00% | 349 | 5.374 | 18.27 |
| 68 | `isda_k_0_20cm_ppm` | `float64` | 0 | 0.00% | 349 | 134.9 | 613.3 |
| 69 | `isda_k_20_50cm_ppm` | `float64` | 0 | 0.00% | 349 | 98.71 | 572.8 |
| 70 | `isda_zn_0_20cm_ppm` | `float64` | 0 | 0.00% | 349 | 0.7302 | 4.856 |
| 71 | `isda_zn_20_50cm_ppm` | `float64` | 0 | 0.00% | 349 | 0.526 | 3.419 |
| 72 | `isda_s_0_20cm_ppm` | `float64` | 0 | 0.00% | 349 | 4.491 | 26.41 |
| 73 | `isda_s_20_50cm_ppm` | `float64` | 0 | 0.00% | 349 | 2.935 | 16.85 |
| 74 | `isda_valid_fraction` | `float64` | 0 | 0.00% | 65 | 0.9938 | 1 |
| 75 | `isda_source` | `str` | 0 | 0.00% | 1 | - | - |
| 76 | `isda_weighting` | `str` | 0 | 0.00% | 1 | - | - |
