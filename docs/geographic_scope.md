# Geographic Scope

- **Region:** Oromia Regional State, Ethiopia (`adm1_name = "Oromia"`, `adm1_pcode = "ET04"`).
- **Administrative Units:** **349 woredas (`adm3_pcode`)** across **22 zones (`adm2_name`)**.
- **Boundary Source:** `projects/ethiopia-crop-yield-research/assets/eth_admin3` (HDX / UN OCHA Ethiopia COD-AB v04, valid `2025-01-01`).
- **Exclusions:** 18 `Contested` boundary features in `eth_admin3` were excluded when filtering `adm1_name == "Oromia"`.
- **Small & Low-Cropland Woredas:**
  - `small_area_flag = 1`: 11 urban/town woredas with `area_km2 < 15` (down to `3.03 km²`), where coarse grids (ERA5-Land ~11.1 km, CHIRPS ~5.6 km, TerraClimate ~4.6 km, SoilGrids 250 m) span boundary edges.
  - `low_crop_flag = 1`: 26 pastoral/agro-pastoral woredas with `cropland_fraction < 0.05` (13 have `< 0.01`), where cropland-weighted soil and vegetation statistics rely on very small areas.
- **Canonical Mapping:** See [`data/metadata/administrative_units.csv`](../data/metadata/administrative_units.csv) and [`reports/geographic_consistency_report.md`](../reports/geographic_consistency_report.md).
