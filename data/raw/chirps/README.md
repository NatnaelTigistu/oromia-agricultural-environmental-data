# CHIRPS Woreda Rainfall Indicators (Oromia, 2015–2024)

Validated monthly and derived annual CHIRPS rainfall indicators for **Oromia Region, Ethiopia (`ET04`, 349 woredas)**, keyed by `adm3_pcode` for direct joining with `soil_topography_woreda_static.csv` and `TerraClimate_ERA5Land` (`adm3_pcode` ↔ `admin_code`).

## Files

- `chirps_monthly_woreda_2015_2024.csv` — 41,880 rows (349 woredas × 12 months × 10 years) × 20 columns.
- `chirps_annual_woreda_2015_2024.csv` — 3,490 rows (349 woredas × 10 years) × 7 columns (`annual_total_mm`, `monthly_mean_mm`, `monthly_sd_mm`, `annual_rainy_days`, `monthly_cv`).
- `merge_validate_chirps.py` — Reproducible merge, integrity/plausibility validation, and annual derivation script.

## Methodological Notes & Caveats

1. **Spatial aggregation:** Monthly indicators are computed per CHIRPS pixel first, then spatially averaged over each woreda (`ee.Reducer.mean()`). Consequently, `rainy_days` and `max_dry_spell_days` are spatial averages of pixel-level counts and can be non-integer; they are **not** computed from a woreda-mean daily rainfall series.
2. **Month boundaries:** `max_dry_spell_days` is cut at month boundaries (a dry spell spanning two months is counted separately in each month). In contrast, `max5day_mm` uses 5-day rolling windows ending on each day of the month, so windows at the start of a month cross into the prior month.
3. **Standard deviation (`sd_daily_mm`):** Population SD (`ee.Reducer.stdDev()`) of daily precipitation values within the month.
4. **Rainy-day threshold:** Rainy day is defined as `>= 1 mm/day` (`RAIN_THRESH = 1`). Consider a sensitivity check at `5 mm/day` if modeling effective crop rainfall.
5. **Spatial resolution & small woredas:** CHIRPS native resolution is ~5.57 km (`SCALE = 5566 m`, ~31 km² per pixel). Small woredas (e.g., the 11 urban/town woredas `< 15 km²` flagged by `small_area_flag = True` in `soil_topography_woreda_static.csv`, down to `3.03 km²`) receive values from the few pixel(s) they overlap and are not independent of neighboring woredas. Use `small_area_flag` for sensitivity checks.
6. **Missing values:** Missing values remain empty (`NaN`) and are never filled with `0`. Validation confirmed `0` empty cells across all 41,880 rows.

## Validation Summary

- **Completeness:** 10 yearly CSVs (`2015`–`2024`), 4,188 rows each = 41,880 monthly rows; 0 duplicates on `(adm3_pcode, year, month)`; 0 missing values; leap-year Februarys (`2016`, `2020`, `2024`) verified at 29 days.
- **Plausibility:** `total_mm >= 0`, `0 <= rainy_days <= n_days_in_month`, `0 <= max_daily_mm <= max5day_mm`, `max_daily_mm <= total_mm`, `0 <= max_dry_spell_days <= n_days_in_month`, `max |total_mm - mean_mm_day * n_days_in_month| = 1.73e-05`.
- **Cross-dataset compatibility:** Exact 349-woreda match with `soil_topography_woreda_static.csv` and `TerraClimate_ERA5Land` (`41,880` rows); `total_mm` correlates at `r = 0.890` with `tc_pr_mm` and `r = 0.755` with `era5_precip_mm`.
