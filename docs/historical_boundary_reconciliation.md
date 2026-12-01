# Historical Administrative Boundary Reconciliation Guide

**Status:** **Pending CSA Yield Data & Historical Boundary Crosswalk**  

---

## 1. The Boundary Limitation
All five environmental datasets in `data/processed/monthly/oromia_environmental_monthly.csv` and `data/processed/static/oromia_soil_topography_static.csv` were extracted using **`eth_admin3` v04 (valid 2025-01-01)**, filtered to `adm1_name == "Oromia"` (**349 woredas**, 22 zones, 18 `Contested` features excluded).

While all environmental sources are **100% internally consistent** on `adm3_pcode`, applying 2025 boundaries retrospectively across 2015–2024 **does not establish historical administrative equivalence** with CSA/ESS agricultural survey records from 2015–2023.

---

## 2. Why Historical CSA Records May Differ
1. **Woreda Splits & New Zones:** Ethiopia and Oromia created new zones (e.g., East Bale, East Borena) and split/reassigned woredas between 2015 and 2025.
2. **Name Ambiguity & Spelling Variants:** Transliterations from Afaan Oromo/Amharic vary across CSA bulletins (e.g., spacing, hyphens, `town` suffixes). Joining on `adm3_name` alone is unsafe.
3. **Zone-Level Reporting:** CSA's Annual Agricultural Sample Survey (AgSS) is frequently published at **Zone (`adm2`)** level rather than **Woreda (`adm3`)** level.

---

## 3. Required Reconciliation Protocol (When CSA Data Arrives)
1. **Do not invent a crosswalk** prior to inspecting the actual CSA file's administrative codes, names, and reporting year.
2. **Split/Merged Woredas:** Build an explicit, documented crosswalk table mapping historical CSA units to `adm3_pcode` (using area-weighted or cropland-weighted aggregation if a historical parent woreda was later split).
3. **Zone-Level Fallback:** If CSA data is only available at `adm2` (Zone) level, aggregate `oromia_environmental_monthly.csv` from `adm3` to `adm2` using cropland-area weights (`area_km2 * cropland_fraction`), rather than unweighted arithmetic means.
