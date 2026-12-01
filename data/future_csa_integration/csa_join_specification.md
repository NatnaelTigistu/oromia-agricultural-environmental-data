# CSA Agricultural Data Integration Specification

## 1. Purpose
This document specifies how future Central Statistical Agency (CSA) / Ethiopian Statistical Service (ESS) crop-yield records must be validated, temporally aligned, and joined with the cleaned Oromia environmental dataset (`oromia_environmental_monthly.csv` and `oromia_soil_topography_static.csv`).

**No artificial CSA observations have been created.**

## 2. Conceptual Join Keys
- **If CSA data is Woreda-level (`adm3`):** `(adm3_pcode, production_year, season, crop)`
- **If CSA data is Zone-level (`adm2`):** `(adm2_pcode, production_year, season, crop)` — requires aggregating woreda-level environmental variables to Zone level using cropland-area weights (`area_km2 * cropland_fraction`).

## 3. Critical Alignment Rules
1. **Calendar Conversion:** Ethiopian Statistical Service (CSA) reports often use the Ethiopian Calendar (EC) agricultural year (e.g., `2012/13 E.C.` for the *Meher* 2020 harvest). Convert explicitly to Gregorian `year` and `month` before joining.
2. **Boundary Reconciliation:** The environmental dataset uses `eth_admin3` v04 (349 woredas, valid 2025-01-01). Historical CSA records (2015–2023) may reflect older woreda or zone boundaries (e.g., before East Bale or East Borena splits). Reconcile via `adm3_pcode` or verified spatial crosswalks—never fuzzy-merge on names alone.
3. **Crop-Season Windowing & Leakage Prevention:**
   - Do **not** average all 12 calendar months.
   - Aggregate monthly CHIRPS, TerraClimate, ERA5-Land, and Landsat features over the verified crop-specific growing window (e.g., planting to peak vegetative/grain-filling stage) based on MoA/FAO crop calendars for Oromia.
   - If the model is intended for **pre-harvest forecasting**, exclude all months after the forecast cutoff date.
4. **Target Definition:** Predict **yield** (`yield_qt_ha = production_qt / area_ha`), **not** total production (`production_qt`), which is dominated by cultivated area.

## 4. Illustrative Expected Output Schema (Placeholders Only)

| adm3_pcode | adm2_name | year | season | crop | yield_qt_ha | meher_rain_mm | meher_tmean_c | meher_ndvi_peak | elevation_crop_mean | phh2o_0_30cm_ph |
|---|---|---|---|---|---|---|---|---|---|---|
| `ET040801` | Arsi | 2020 | Meher | Maize | `[CSA_VALUE]` | `[AGG_CHIRPS]` | `[AGG_TC]` | `[AGG_LANDSAT]` | `[STATIC_DEM]` | `[STATIC_SOIL]` |
| `ET040801` | Arsi | 2020 | Meher | Wheat | `[CSA_VALUE]` | `[AGG_CHIRPS]` | `[AGG_TC]` | `[AGG_LANDSAT]` | `[STATIC_DEM]` | `[STATIC_SOIL]` |
