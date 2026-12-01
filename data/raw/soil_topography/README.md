# Oromia Woreda Static Topography & Soil Feature Table (`final/`)

This directory contains the validated, documented, static (time-invariant) woreda-level (`adm3_pcode`) feature tables for **Oromia Region, Ethiopia (`ET04`, 349 woredas)**, prepared for joining with crop yield and climate data.

## Output Files

- [`soil_topography_woreda_static.csv`](soil_topography_woreda_static.csv) — Primary merged dataset (349 rows × 65 columns): Copernicus DEM GLO-30 topography + SoilGrids 250 m properties (including both raw exported `nitrogen_*_gkg`, corrected `nitrogen_*_gkg_corrected`, and reliability flags `low_crop_flag`, `small_area_flag`).
- [`isda_nutrients_woreda_static.csv`](isda_nutrients_woreda_static.csv) — Separate iSDAsoil 30 m extractable nutrients (P, K, Zn, S at 0–20 and 20–50 cm; 349 rows × 18 columns).
- [`soil_topography_isda_woreda_static.csv`](soil_topography_isda_woreda_static.csv) — Convenience combined table merging `soil_topography_woreda_static.csv` and `isda_nutrients_woreda_static.csv` on `adm3_pcode` (349 rows × 76 columns; SoilGrids columns are never replaced by iSDA columns).
- [`data_dictionary.csv`](data_dictionary.csv) — Column-level metadata (source, unit, depth, weighting, processing, caveats) updated for `v3.0`.
- [`validation_report.md`](validation_report.md) — Full results of partition, nitrogen scale, shared-mask, plausibility, and iSDA validation checks.

## Methods & Versions

- **Extraction scripts:** GEE `v3.0 (2026-11-29)` for topography (`topo_scale_m = 30`) and SoilGrids (`soil_scale_m = 250`); GEE `v2.0 (2026-11-28)` for iSDAsoil (`30 m`).
- **Boundaries:** `eth_admin3` asset filtered to `adm1_name == "Oromia"` (349 woredas, keyed by `adm3_pcode`).
- **Cropland weighting:** ESA WorldCover v200 (2021, 10 m, class 40) converted to per-pixel cropland fraction (`0–1`).
- **Topography:** Copernicus DEM GLO-30 (30 m). `elevation_stdDev` and `slope_stdDev` were computed in `v3.0` as $\sqrt{\mathbb{E}[x^2] - (\mathbb{E}[x])^2}$ rather than Earth Engine's built-in `stdDev` reducer (differences up to ~0.4 m on `elevation_stdDev` due to edge-pixel weighting). `aspect` is a circular mean from mean `sin`/`cos` excluding flat pixels.
- **Nitrogen correction:** The `projects/soilgrids-isric/nitrogen_mean` asset stores values about 10× higher than the catalog documentation states. The raw median at 1 km over Oromia is 2863 for 0–5 cm, which gives 2.86 g/kg when divided by 1000. This was confirmed on 2026-11-29. Both raw columns and corrected `nitrogen_*_gkg_corrected` (`raw / 10`, yielding C:N ratios ~10.6–12.4) are included. **Keep using `nitrogen_*_gkg_corrected`; never use the raw `nitrogen_*_gkg` columns.**
- **Reliability flags:** `low_crop_flag` (`cropland_fraction < 0.05`, 26 woredas) and `small_area_flag` (`area_km2 < 15`, 11 woredas) are included instead of dropping rows, allowing model sensitivity testing.

## Data Sources & Citations

1. **Copernicus DEM GLO-30 (30 m):** European Space Agency / Copernicus Programme (`COPERNICUS/DEM/GLO30`). Licence: Copernicus DEM Licence.
2. **ESA WorldCover v200 (2021, 10 m):** Zanaga et al. (2022), ESA WorldCover 10 m 2021 v200 (`ESA/WorldCover/v200`). Licence: CC BY 4.0.
3. **SoilGrids 250 m v2.0:** Poggio et al. (2021), *SOIL*, 7, 217–240 (`projects/soilgrids-isric/*_mean`). Licence: CC BY 4.0.
4. **iSDAsoil 30 m:** Miller et al. (2021) / Hengl et al. (2021), *Scientific Reports*, 11, 6728 (`ISDASOIL/Africa/v1/*`). Licence: CC BY 4.0.

## Known Limitations

- **Digital Surface Model (DSM):** GLO-30 includes tree canopies and buildings, not bare-earth terrain.
- **2021 Cropland Snapshot:** ESA WorldCover v200 reflects 2021 land cover and does not distinguish crop types.
- **Area-Weighting & Small Woredas:** 11 urban/town woredas are `< 15 km²` (down to `3.03 km²`), where 250 m SoilGrids pixels are coarse relative to woreda boundaries.
- **Low-Cropland Woredas:** 13 pastoral/agro-pastoral woredas have `cropland_fraction < 0.01` (26 have `< 0.05`); their cropland-weighted averages are derived from very small areas and are less reliable.
- **Soil Mask Assumption:** `soil_valid_fraction` uses the `soc` 0–5 cm valid-data mask as a proxy for all 32 SoilGrids bands (no partial-band missingness observed in Oromia).

## Reproducibility

From the repository root:

```bash
python3 -m venv .venv
.venv/bin/pip install pandas
.venv/bin/python scripts/build_final_dataset.py
```
