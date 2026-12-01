# Landsat 8/9 Monthly Vegetation Indices (Oromia, 2015–2024)

Clean, merged, woreda-level monthly dataset extracted from Landsat 8 & 9 Collection 2 Level 2 (`LANDSAT/LC08/C02/T1_L2` + `LANDSAT/LC09/C02/T1_L2`) over Oromia cropland pixels (ESA WorldCover v200 class 40, >= 50% of 30 m pixel).

## Files
- `landsat_monthly_woreda_2015_2024.csv` — Single analysis-ready monthly panel (`41,880` rows = `349` woredas × `12` months × `10` years, `22` columns), sorted by `(year, month, adm3_pcode)`.
- `merge_validate_landsat.py` — Reproducible merge, schema-standardization, and validation script reading from `../landsat_exports/`.

## Cleaning & Standardization Applied
1. **Merged 40 partitioned exports** (`2015–2024`, 4 area-balanced parts per year).
2. **Standardized join keys** from GEE export column names (`admin_code`, `admin_name`, `zone_name`, `region_name`) to `adm3_pcode`, `adm3_name`, `adm2_name`, `adm1_name` so the file joins directly on `(adm3_pcode, year, month)` with `CHIRPS_2015_2024/chirps_monthly_woreda_2015_2024.csv` and on `adm3_pcode` with `final/soil_topography_woreda_static.csv`.
3. **Converted `-9999` sentinels to empty/`NaN`**: `1,527` woreda-months (`3.65%`) had `valid_pixel_fraction == 0` (mostly heavy *Kiremt* cloud cover) and were converted from `-9999` to empty cells (`NaN` in pandas/R) while preserving all rows to keep a balanced panel.
4. **Validated integrity**: confirmed 0 duplicate `(adm3_pcode, year, month)` keys, exact 12-month completeness per woreda-year, `n_images_l9 == 0` prior to 2021, `ndvi_max_mean >= ndvi_mean`, and valid physical index ranges.
