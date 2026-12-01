# Data Quality & Known Corrections

## 1. Completeness & Missingness
- **CHIRPS, TerraClimate, ERA5-Land, Static Soil/Topography:** 0% missing values across all 41,880 monthly rows and 349 static woreda rows.
- **Landsat 8/9 Vegetation:** All 41,880 rows are present, but **1,527 woreda-months (3.65%)** have `NaN` vegetation indices because `valid_pixel_fraction == 0` under persistent cloud cover (peaking at **17.05% in July** and **11.09% in August**). Raw `-9999` sentinels are converted to `NaN` and never zero-filled.

## 2. SoilGrids Nitrogen 10× Scale Correction
- The `projects/soilgrids-isric/nitrogen_mean` GEE asset stores values ~10× higher than documented in the SoilGrids catalog (confirmed 2026-11-29: Oromia 0–5 cm raw median `2863` → `2.86 g/kg`, not `28.6 g/kg`).
- Raw `nitrogen_*_gkg` is preserved in `data/raw/soil_topography/`, while `nitrogen_*_gkg_corrected` (`raw / 10`, giving plausible C:N ratios ~10.6–12.4) is used in all processed datasets.

## 3. Climate Variable Trust Levels
- **Primary Precipitation:** Use `chirps_total_mm` (~5.57 km). `tc_pr_mm` and `era5_precip_mm` are retained for QC only (ERA5-Land runs wet in highlands).
- **Primary PET & Wind:** Use `tc_pet_mm` and `tc_vs_ms`. `era5_pev_mm` exceeds `400 mm/month` in 6.7% of rows and is flagged (`era5_pev_extreme_flag`).

## 4. Detailed Reports
- [`reports/data_quality_report.md`](../reports/data_quality_report.md)
- [`reports/validation_report.md`](../reports/validation_report.md)
- [`reports/soil_topography_validation_report.md`](../reports/soil_topography_validation_report.md)
