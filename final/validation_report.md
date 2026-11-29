# Validation Report — Oromia Woreda Static Topography & Soil Extraction

**Date:** 2026-11-29  
**Source Exports:** GEE Script `v3.0 (2026-11-29)` (topography & SoilGrids), GEE Script `v2.0 (2026-11-28)` (iSDAsoil)  
**Input Directory:** `inputs/` (copies of the 17 validated raw CSVs; original files in repo root untouched)

---

## 1. Folder Inventory & File Selection

- **Used (17 files, copied to `inputs/`):**
  - `topo_woreda_part{1..8}of8.csv` (8 partitions: 43, 43, 43, 44, 44, 44, 44, 44 rows = 349 rows; 25 columns)
  - `soil_woreda_part{1..8}of8.csv` (8 partitions: 43, 43, 43, 44, 44, 44, 44, 44 rows = 349 rows; 42 columns)
  - `isda_nutrients_woreda_static.csv` (349 rows; 18 columns)
- **Ignored (8 files, left untouched in repo root):**
  - `isda_nutrients_woreda_static_TEST.csv`
  - `soil_topography_data_dictionary.csv` (obsolete v2 dictionary)
  - `soil_topography_data_dictionary_TEST.csv`
  - `soil_topography_woreda_static_TEST.csv`
  - `soil_woreda_part1of1_TEST.csv`, `soil_woreda_part1of8_PILOT.csv`
  - `topo_woreda_part1of1_TEST.csv`, `topo_woreda_part1of8_PILOT.csv`
- **Duplicate downloads (`(1)`):** None found.

---

## 2. Partition Merge & Woreda Count Verification

- **Row counts & uniqueness:**
  - `topo`: 349 rows, 349 unique `adm3_pcode` (0 duplicates, 0 nulls).
  - `soil`: 349 rows, 349 unique `adm3_pcode` (0 duplicates, 0 nulls).
  - `isda`: 349 rows, 349 unique `adm3_pcode` (0 duplicates, 0 nulls).
- **Key alignment:** Inner/outer merge on `adm3_pcode` yielded `349` matched rows (`0` left-only, `0` right-only).
- **Shared column consistency:** `adm3_name`, `adm2_name`, `adm2_pcode`, `adm1_name` (`Oromia`), `adm1_pcode` (`ET04`), `area_km2` (max abs diff `0.0`), and `script_version` (`v3.0 (2026-11-29)`) matched identically across topo and soil.
- **Official count caveat:** All three independent GEE exports (`topo`, `soil`, `isda`) contain **349** woredas for Oromia (`ET04`). This matches the `eth_admin3` asset filtered to `adm1_name == "Oromia"`, though it has not been cross-checked against an external HDX COD-AB release outside this workspace.

---

## 3. SoilGrids Nitrogen Scale & Conversion Factors

### Official ISRIC SoilGrids 2.0 / GEE (`projects/soilgrids-isric/*_mean`) Documentation
- `soc`: mapped `dg/kg` -> divide by `10` -> `g/kg`
- `phh2o`: mapped `pH * 10` -> divide by `10` -> `pH`
- `clay`, `sand`, `silt`: mapped `g/kg` -> divide by `10` -> `%` (`g/100g`)
- `cec`: mapped `mmol(c)/kg` -> divide by `10` -> `cmol(c)/kg`
- `bdod`: mapped `cg/cm³` -> divide by `100` -> `kg/dm³`
- `nitrogen`: documented as mapped `cg/kg` -> divide by `100` -> `g/kg`

### Empirical Findings in `soil_woreda_part*of8.csv`
Across all 349 woredas and 4 depths, raw exported `nitrogen_*_gkg` is **~10× too high**, producing pedologically unrealistic `soc / nitrogen` (C:N) ratios of ~1.06–1.25:

| Depth | `soc` median (g/kg) | Raw `nitrogen` median (g/kg) | Raw `soc / nitrogen` median (min–max) | Corrected `nitrogen` (`/ 10`) median (g/kg) | Corrected `C:N` median (mean) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 0–5 cm | 40.955 | 33.971 | 1.245 (0.932–3.613) | 3.397 | 12.445 (12.700) |
| 5–15 cm | 27.184 | 21.410 | 1.229 (0.942–1.678) | 2.141 | 12.294 (12.418) |
| 15–30 cm | 19.987 | 17.247 | 1.111 (0.810–1.634) | 1.725 | 11.106 (11.375) |
| 30–60 cm | 14.095 | 12.290 | 1.062 (0.780–1.556) | 1.229 | 10.625 (10.954) |

**Conclusion & Action Taken:**  
The `projects/soilgrids-isric/nitrogen_mean` asset stores values about 10× higher than the catalog documentation states. The raw median at 1 km over Oromia is 2863 for 0–5 cm, which gives 2.86 g/kg when divided by 1000. This was confirmed on 2026-11-29.

In `final/soil_topography_woreda_static.csv`, **raw `nitrogen_*_gkg` columns are preserved untouched**, and corrected `nitrogen_*_gkg_corrected` columns (`raw / 10`, equivalent to `/ 1000` from the raw GEE asset) are added alongside them. **Keep using `nitrogen_*_gkg_corrected`; never use the raw `nitrogen_*_gkg` columns.**

> **Caution on other SoilGrids layers:** Confirming `nitrogen_mean` only proves nitrogen is off by 10×. Other layers look plausible (`phh2o` 5.3–8.1 in topsoil, `clay + sand + silt` ~100%, `bdod` 1.0–1.4 kg/dm³, `soc` 17–66 g/kg which yields consistent C:N ratios with corrected nitrogen), but plausibility is not raw-raster proof; raw-asset spot checks on `soc_mean` and `cec_mean` can be run if full certainty is needed.

---

## 4. Shared-Mask Assumption (`soil_valid_fraction`)

- **Missing values:** `0` missing values across all 32 SoilGrids property columns and all 349 woredas.
- **`soil_valid_fraction` distribution:** min `0.909536`, 25% `0.998897`, median `0.999955`, mean `0.997262`, max `1.000000`.
- **Low-validity woredas (`< 0.5` or `0`):** `0` woredas.
- **Mask mismatches:** `0` woredas had any missing soil column when `soil_valid_fraction > 0`. The shared-mask assumption did not produce partial-band missingness in Oromia.

---

## 5. Plausibility & Reliability Checks

### Range & Consistency Checks (349 woredas)
- **Missing cells:** `0` across all 65 columns in `soil_topography_woreda_static.csv`.
- **Elevation (`elevation_mean`, `elevation_crop_mean`):** `919.85–3295.36 m` (all within `300–4400 m`).
- **Slope (`slope_mean`, `slope_crop_mean`):** `0.63–19.60°` (all-pixel), `0.48–13.55°` (cropland-weighted).
- **Aspect (`aspect_mean`, `aspect_crop_mean`):** `0.13–359.74°` (all within `0–360°`).
- **Fractions (`cropland_fraction`, `soil_valid_fraction`, elevation shares):** All within `[0, 1]`.
- **Northness / Eastness:** All within `[-1, 1]`.
- **Elevation band shares sum:** Max absolute deviation from `1.0` is `1.33e-15` (`0` outside `[0.999, 1.001]`).
- **Soil pH (`phh2o_*_ph`):** `5.33–8.55` across all depths (`0` outside `4.0–9.0`).
- **Texture (`clay + sand + silt`):** Sums range from `98.97%` to `102.19%` across all depths (median `100.00%`, `0` outside `[95, 105]`).
- **Bulk density (`bdod_*_kgdm3`):** `0.99–1.44 kg/dm³`, increasing with depth as expected.
- **CEC (`cec_*_cmolckg`):** `20.58–57.34 cmol(c)/kg`.
- **SOC depth trend:** Strictly decreasing with depth for `349/349` woredas (`0–5 > 5–15`), `346/349` (`5–15 > 15–30`), and `349/349` (`15–30 > 30–60`). The 3 exceptions (`ET041014` Midhaga Tola, `ET042106` Dawe Ketchen, `ET042104` Rayitu) have slightly higher 15–30 cm SOC than 5–15 cm SOC.

### Reliability Flags: Very Low Cropland & Small Urban Woredas
Instead of dropping rows, two boolean flags are included in `final/soil_topography_woreda_static.csv` (and `soil_topography_isda_woreda_static.csv`) so downstream models can test sensitivity to excluding them:
- `low_crop_flag` (`True` when `cropland_fraction < 0.05`, 26 woredas)
- `small_area_flag` (`True` when `area_km2 < 15`, 11 woredas)

- **13 woredas with `cropland_fraction < 0.01`** (extreme caution — cropland-weighted soil/topo averages come from <1% of woreda area, mostly pastoral Borena / East Borena / East Bale / East Hararge):
  - `ET041219` Dilo (`0.000009`), `ET041290` Guchi (`0.000178`), `ET042208` Wachile (`0.000752`), `ET041098` Kumbi (`0.001410`), `ET041210` Moyale (OR) (`0.001732`), `ET041295` Elwaya (`0.002540`), `ET042209` Dhas (`0.003350`), `ET042207` Arero (`0.003830`), `ET041212` Teltale (`0.006968`), `ET041291` Dubluk (`0.007659`), `ET041216` Miyo (`0.007825`), `ET042206` Gumi Idalo (`0.007954`), `ET042104` Rayitu (`0.008468`).
- **26 woredas with `cropland_fraction < 0.05`** (includes the 13 above plus 13 additional woredas: Meyu Muleke, Sale Nono, Gura Damole, Lege Hida, Dire, Anfilo, Gomole, Seweyna, Birbirsa Kojowa, Nenesebo, Kokosa, Kercha, Dugda Dawa).
- **11 small urban/town woredas with `area_km2 < 15 km²`** (where 250 m SoilGrids pixels are coarse relative to polygon size):
  - `ET041097` Deder town (`3.03 km²`), `ET040914` Bedesa town (`3.03 km²`), `ET041000` Babile town (`3.41 km²`), `ET041902` Shambu town (`5.15 km²`), `ET040799` Metehara town (`5.72 km²`), `ET040905` Chiro town (`5.93 km²`), `ET041700` Dodola town (`8.28 km²`), `ET041503` Kercha town (`8.44 km²`), `ET041621` Bedele town (`8.55 km²`), `ET042201` Negele town (`8.97 km²`), `ET040613` Fiche town (`13.38 km²`).

---

## 6. iSDAsoil Nutrients Validation (`isda_nutrients_woreda_static.csv`)

- **Coverage:** 349/349 Oromia woredas matched identically on `adm3_pcode`; `0` missing values.
- **Validity:** `isda_valid_fraction` min = `0.993772`, median = `1.000000` (`0` woredas `< 0.5`).
- **Back-transformation check:** GEE catalog docs for `ISDASOIL/Africa/v1/{phosphorus,potassium,zinc,sulphur}_extractable` confirm log-transformed storage requiring `exp(stored / 10) - 1` to obtain ppm (`mg/kg`). Observed ranges confirm this transform was applied properly:
  - Extractable P (`0–20 cm` / `20–50 cm`): `6.72–19.79` / `5.37–18.27` ppm
  - Extractable K (`0–20 cm` / `20–50 cm`): `134.87–613.31` / `98.71–572.75` ppm
  - Extractable Zn (`0–20 cm` / `20–50 cm`): `0.73–4.86` / `0.53–3.42` ppm
  - Extractable S (`0–20 cm` / `20–50 cm`): `4.49–26.41` / `2.94–16.85` ppm
