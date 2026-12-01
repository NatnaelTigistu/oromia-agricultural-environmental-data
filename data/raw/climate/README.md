# Oromia woreda-level monthly climate: TerraClimate + ERA5-Land, 2015-2024

**Assignment 2** | Responsible member: Melkamu | Status: **extraction complete and validated**

Script: `oromia_climate_terraclimate_era5land_v4.js` (Google Earth Engine). Validator: `validate_climate_csv.py`.

## 1. Summary

Monthly climate features for all **349 woredas of Oromia**, January 2015 to December 2024 (120 months), from two datasets, delivered as two CSVs with one row per `admin_code + year + month`:

| Deliverable | Rows | Columns |
|---|---|---|
| `terraclimate_woreda_monthly_2015_2024.csv` | 41,880 | 20 |
| `era5land_woreda_monthly_2015_2024.csv` | 41,880 | 22 |

The same data was exported as four spatial parts per dataset (`..._part_01` to `..._part_04`; 88 / 87 / 87 / 87 woredas) and then merged. All checks in section 8 passed. Three data-quality cautions (section 9) must be read before using the ERA5-Land evaporation, rainfall and wind columns.

## 2. Boundary

| Item | Value |
|---|---|
| Earth Engine asset | `projects/crop-yield-data-mining-516112/assets/eth_admin3` (the shared `eth_admin3` shapefile, unedited) |
| Features before filter | 1,148 woredas (admin level 3, all polygons) |
| Filter | `adm1_name == 'Oromia'` |
| Features after filter | **349** (18 further features are labelled `Contested` and are excluded) |
| Fields used | code `adm3_pcode` (unique, no blanks), name `adm3_name`, zone `adm2_name` (22 zones), region `adm1_name` |
| Output keys | `admin_code`, `admin_name`, `zone_name`, `region_name` |
| Boundary version | `v04`, valid 2025-01-01. Current boundaries are used for the whole 2015-2024 period. |

The 349 codes and names in the output were compared with the shapefile: they match exactly.

## 3. Sources and method

| | TerraClimate | ERA5-Land |
|---|---|---|
| Earth Engine collection | `IDAHO_EPSCOR/TERRACLIMATE` | `ECMWF/ERA5_LAND/MONTHLY_AGGR` |
| Native resolution | 4,638.3 m (~4.6 km) | 11,132 m (~11 km) |
| Reduction scale | 4,638.3 m (native) | 11,132 m (native) |
| Reducer | mean over the woreda polygon (area-weighted by pixel coverage) | same |
| Period | 2015-01 to 2024-12 | 2015-01 to 2024-12 |

Partition rule: Oromia woredas sorted by `adm3_pcode`; the woreda at sorted position *i* goes to part (*i* mod 4). Each part was exported and checked separately. For each year the 12 monthly images are stacked into one multi-band image and reduced once, then split into one row per woreda-month. `tileScale` was 1 and no task needed a change.

If the polygon mean were null (woreda smaller than a pixel), the centroid pixel would be used and counted in `centroid_fallback`. **This was never needed: `centroid_fallback` is 0 in all 83,760 rows.** Even the smallest town woredas (3-10 km2) received a polygon mean, equal to the value of the pixel they overlap.

## 4. TerraClimate columns (`tc_`)

Scale factors are from the Earth Engine catalog and were applied **once**. Only converted values are exported.

| Column | Band | Conversion | Unit |
|---|---|---|---|
| tc_tmmn_c | tmmn | x 0.1 | degC |
| tc_tmmx_c | tmmx | x 0.1 | degC |
| tc_tmean_c | derived | (tc_tmmn_c + tc_tmmx_c) / 2 | degC |
| tc_aet_mm | aet | x 0.1 | mm |
| tc_pet_mm | pet | x 0.1 | mm |
| tc_def_mm | def | x 0.1 | mm |
| tc_soil_mm | soil | x 0.1 | mm |
| tc_vpd_kpa | vpd | x 0.01 | kPa |
| tc_vap_kpa | vap | x 0.001 | kPa |
| tc_vs_ms | vs | x 0.01 | m/s |
| tc_srad_wm2 | srad | x 0.1 | W/m2 |
| tc_pdsi | pdsi | x 0.01 (catalog scale) | dimensionless |
| tc_pr_mm | pr | none (catalog unit is mm) | mm, **QC only** |

## 5. ERA5-Land columns (`era5_`)

| Column | Source / formula | Unit |
|---|---|---|
| era5_t2m_mean_c, _min_c, _max_c | temperature_2m, _min, _max minus 273.15 | degC |
| era5_td2m_mean_c, _min_c, _max_c | dewpoint_temperature_2m, _min, _max minus 273.15 | degC |
| era5_rh_pct | Magnus formula: 100 x exp(17.625 Td/(243.04+Td)) / exp(17.625 T/(243.04+T)), T and Td in degC (Alduchov and Eskridge, 1996); computed per pixel, clamped 0-100, then averaged | % |
| era5_u10_ms, era5_v10_ms | u and v components of 10 m wind (monthly mean) | m/s |
| era5_wind_speed_ms | sqrt(u^2 + v^2) per pixel, then averaged | m/s |
| era5_wind_dir_deg | direction the wind comes FROM, clockwise from north, atan2(-u, -v) mod 360, computed from the woreda-mean u and v (optional feature) | degrees |
| era5_surface_pressure_kpa | surface_pressure / 1000 | kPa |
| era5_ssrd_wm2 | surface_solar_radiation_downwards_sum (J/m2 per month) / (days in month x 86,400) | mean W/m2 |
| era5_pev_mm | abs(potential_evaporation_sum) x 1000 (ECMWF sign convention is negative for evaporation) | mm per month |
| era5_precip_mm | total_precipitation_sum x 1000 | mm per month, **QC only** |

In `MONTHLY_AGGR` the `*_sum` bands are monthly totals. The three ERA5-Land evaporation-component bands (documented swapped values) were **not used**. Rainfall from TerraClimate and ERA5-Land is never added together; CHIRPS is the primary rainfall dataset.

Common columns in both files: `admin_code, admin_name, zone_name, region_name, year, month, centroid_fallback`.

## 6. Run log

| Step | What | Result |
|---|---|---|
| TEST | 5 woredas, 3 months (v4) | 15 rows per file; TerraClimate values identical to the earlier v3 test (max difference 0.0) |
| PILOT | about 50 woredas, years 2015 / 2019 / 2023 | 1,800 rows per file, all checks passed |
| Part 01 (index 0) | 88 woredas | 10,560 rows per dataset, passed |
| Part 02 (index 1) | 87 woredas | 10,440 rows per dataset, passed |
| Part 03 (index 2) | 87 woredas | 10,440 rows per dataset, passed |
| Part 04 (index 3) | 87 woredas | 10,440 rows per dataset, passed |
| Merge | 4 parts per dataset | 41,880 rows per dataset, passed |

Task start and end times were not recorded.

## 7. Issue found and fixed during testing

The first version computed wind direction with the arguments of Earth Engine's `atan2` in the wrong order, giving 90 degrees minus the correct angle. It was found in the first ERA5-Land test export, corrected in the script, and the validator now checks `era5_wind_dir_deg` against `atan2(-u, -v)`. All delivered files were produced after the fix and pass this check (maximum difference 0.000 degrees).

## 8. Validation results (merged files; full note in `validation_note.md`)

| Check | TerraClimate | ERA5-Land |
|---|---|---|
| Rows | 41,880 (expected 349 x 120) | 41,880 |
| Distinct woredas | 349, equal to the shapefile | 349, equal to the shapefile |
| Months per woreda | 120 for every woreda | 120 for every woreda |
| Years / months present | 2015-2024 / 1-12 | 2015-2024 / 1-12 |
| Duplicate admin_code + year + month | 0 | 0 |
| Blank admin_code / admin_name | 0 | 0 |
| Null values in any feature column | 0 | 0 |
| Each woreda in exactly one spatial part | yes | yes |
| Same keys in both datasets | yes | yes |
| tmmn <= tmmx; tmean = (tmmn+tmmx)/2 | pass | |
| t2m_min <= t2m_max; dewpoint <= air temperature | | pass |
| Wind direction matches atan2(-u,-v); speed >= sqrt(u2+v2) | | pass |
| Values inside plausible physical ranges | pass | pass, except the warnings in section 9 |

Observed ranges (monthly, all woredas):

| TerraClimate | min | mean | max |
|---|---|---|---|
| tc_tmmn_c (degC) | 1.2 | 12.3 | 22.7 |
| tc_tmmx_c (degC) | 15.2 | 26.4 | 38.2 |
| tc_pet_mm | 65.9 | 121.9 | 214.8 |
| tc_def_mm | 0.0 | 53.3 | 203.4 |
| tc_vpd_kpa | 0.07 | 1.06 | 3.69 |
| tc_vs_ms | 0.24 | 1.64 | 5.98 |
| tc_srad_wm2 | 111.6 | 227.5 | 307.2 |
| tc_pdsi | -9.5 | -1.2 | 8.0 |
| tc_pr_mm (QC) | 0.0 | 95.4 | 501.0 |

| ERA5-Land | min | mean | max |
|---|---|---|---|
| era5_t2m_mean_c (degC) | 10.1 | 18.8 | 29.5 |
| era5_rh_pct (%) | 18.3 | 61.9 | 93.2 |
| era5_wind_speed_ms | 0.02 | 0.97 | 5.57 |
| era5_surface_pressure_kpa | 70.7 | 81.3 | 91.2 |
| era5_ssrd_wm2 | 98.1 | 232.9 | 307.8 |
| era5_pev_mm (see 9.1) | 86.3 | 236.9 | 1,139.4 |
| era5_precip_mm (QC, see 9.2) | 0.0 | 134.3 | 1,936.5 |

Agreement between the datasets (all woreda-months): correlation of mean temperature 0.94 (ERA5-Land 0.5 degC cooler on average), solar radiation 0.82, rainfall 0.77, wind speed 0.47.

## 9. Known limitations and cautions

1. **`era5_pev_mm` is low-trust.** It exceeds 400 mm per month in 2,815 rows (6.7%) across 75 woredas and reaches 1,139 mm, mostly in the dry season in southern and south-western woredas (Guji, West Guji, Jimma, Arsi), where TerraClimate `tc_pet_mm` is 110-165 mm. On average it is 1.7 times `tc_pet_mm`. ECMWF documents vegetation-related problems in the ERA5 potential-evaporation field; the exact cause here was not established. **Use `tc_pet_mm` as the PET feature**; use `era5_pev_mm` only as a supplementary variable, with care.
2. **ERA5-Land rainfall runs much wetter than TerraClimate in some highland woredas.** Mean annual rainfall over the 349 woredas is about 1,612 mm (ERA5-Land) against 1,144 mm (TerraClimate), and 168 rows in 27 woredas exceed 800 mm per month (maximum 1,936 mm). Both rainfall columns are QC only; CHIRPS is the primary rainfall. Whether ERA5-Land is biased high should be confirmed against CHIRPS.
3. **ERA5-Land wind speed and direction come from monthly-mean wind components** (resultant wind), so speed is lower than the true mean speed (mean 0.97 m/s against 1.64 m/s for TerraClimate `tc_vs_ms`). Use `tc_vs_ms` as the main wind-speed feature. Wind direction is optional.
4. **ERA5-Land relative humidity** is computed from monthly-mean temperature and dewpoint (per pixel); it is not the average of hourly RH.
5. **`era5_td2m_min_c`** reaches -23.5 degC; its plausibility was not verified independently, so prefer `era5_td2m_mean_c` and `era5_rh_pct`.
6. **Resolution.** TerraClimate (4.6 km) and ERA5-Land (11 km) are coarser than many woredas. Neighbouring small woredas share pixel values and have identical values; values do not represent within-woreda variation. The two datasets come from different models.
7. **Boundaries and provisional data.** Current (2025) woreda boundaries are applied to the whole period. TerraClimate `status` may be provisional for the latest months.
8. `tc_pdsi` ranges from -9.5 to 8.0, which is within the index's possible range but outside its "typical" -4 to +4.

## 10. Files delivered

- `terraclimate_woreda_monthly_2015_2024.csv`, `era5land_woreda_monthly_2015_2024.csv` (merged)
- The eight part files `terraclimate_woreda_monthly_2015_2024_part_01..04.csv` and `era5land_woreda_monthly_2015_2024_part_01..04.csv`
- `oromia_climate_terraclimate_era5land_v4.js` (the production scripts differ only in `MODE` and `PART_INDEX`)
- `validate_climate_csv.py` and `validation_note.md`
- this `README.md`

To reproduce: upload the shapefile as an asset, set `CONFIG.ASSET`, run TEST, PILOT, then PRODUCTION with `PART_INDEX` 0 to 3, then `python3 validate_climate_csv.py --dir <folder>`.
