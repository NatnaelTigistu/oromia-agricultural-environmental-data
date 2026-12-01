# SoilGrids Nitrogen Unit & Scale-Factor Audit

**Status:** **Provisional Working Correction (Evidence-Supported, Pending Live GEE Asset Metadata Verification)**  
**Date:** 2026-12-01  

---

## 1. Exact Asset, Bands, and Extraction Code

- **Earth Engine Asset ID:** `projects/soilgrids-isric/nitrogen_mean`
- **Bands Extracted:** `nitrogen_0-5cm_mean`, `nitrogen_5-15cm_mean`, `nitrogen_15-30cm_mean`, `nitrogen_30-60cm_mean`
- **Extraction Script:** `gee/soil_topography/soil_topography_v3.0_static.js` (lines 171–183):
  ```javascript
  {key: 'nitrogen', factor: 100, suffix: 'gkg'}
  ee.Image('projects/soilgrids-isric/' + p.key + '_mean').select(oldN).divide(p.factor).rename(newN);
  ```
- **Spatial Weighting:** Cropland-fraction weighted mean (ESA WorldCover v200 class 40) at 250 m nominal scale over 349 Oromia woredas (`eth_admin3` v04).

---

## 2. Documented Source Units vs. Observed Values

- **ISRIC SoilGrids 2.0 / GEE Catalog Documentation:** Lists `nitrogen` mapped units as **`cg/kg`** (centigrams per kilogram), requiring division by **`100`** to obtain **`g/kg`**.
- **Raw Exported Values (after `/ 100` in GEE):**

| Depth | Raw Exported `nitrogen_*_gkg` (Min / Median / Max) | `soc_*_gkg` Median | Raw `SOC / N` Median Ratio |
|---|---|---|---|
| `0–5 cm` | 12.609 / **33.971** / 50.988 g/kg | 40.955 g/kg | **1.245** (implausible) |
| `5–15 cm` | 9.101 / **21.410** / 36.968 g/kg | 27.184 g/kg | **1.229** (implausible) |
| `15–30 cm` | 7.728 / **17.247** / 28.145 g/kg | 19.987 g/kg | **1.106** (implausible) |
| `30–60 cm` | 5.425 / **12.290** / 19.273 g/kg | 14.095 g/kg | **1.062** (implausible) |

Typical agricultural topsoils have total nitrogen of ~0.5–5.0 g/kg and `SOC:N` ratios between **8:1 and 15:1**. Values of 34 g/kg (3.4% total N) and C:N ≈ 1.2 are pedologically impossible for mineral agricultural soils in Oromia.

---

## 3. Supporting Evidence & Conversion Applied

1. **Direct Raw-Asset Check (Logged 2026-11-29 in `reports/soil_topography_validation_report.md`):** Inspecting `projects/soilgrids-isric/nitrogen_mean` at 1 km over Oromia yielded a raw stored median of **2,863** for `0–5 cm`, which equals **2.863 g/kg** when divided by **`1,000`** (consistent with raw storage in **`mg/kg`** / ppm rather than `cg/kg`).
2. **Preprocessing Conversion (`scripts/preprocessing/build_soil_topography_static.py` & `scripts/preprocessing/03_clean_sources.py`):** Dividing the GEE-exported values by **`10`** (total divisor **`1,000`** from the raw GEE asset) yields:
   - `0–5 cm`: Min `1.261` / Median **`3.397`** / Max `5.099` g/kg (`SOC:N` median = **`12.445`**)
   - `5–15 cm`: Min `0.910` / Median **`2.141`** / Max `3.697` g/kg (`SOC:N` median = **`12.294`**)
   - `15–30 cm`: Min `0.773` / Median **`1.725`** / Max `2.814` g/kg (`SOC:N` median = **`11.106`**)
   - `30–60 cm`: Min `0.542` / Median **`1.229`** / Max `1.927` g/kg (`SOC:N` median = **`10.625`**)

---

## 4. Remaining Uncertainty & Provenance Preservation

- **Why Provisional:** Live GEE asset band metadata (`system:band_names` / ingestion scale) and original ISRIC SoilGrids v2.0 GeoTIFF headers could not be queried offline in this environment. Until a live GEE/ISRIC metadata audit confirms whether `projects/soilgrids-isric/nitrogen_mean` was ingested in `mg/kg` (`1,000×`) instead of `cg/kg` (`100×`), the `/ 1,000` conversion is classified as an **evidence-supported provisional working correction**.
- **Provenance Preserved:** Uncorrected raw exports remain preserved in `data/raw/soil_topography/soil_topography_woreda_static.csv` (`nitrogen_*_gkg`) alongside `nitrogen_*_gkg_corrected`.
