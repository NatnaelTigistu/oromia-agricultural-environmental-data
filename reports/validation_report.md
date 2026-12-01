# Final Validation Report

Generated automatically by `scripts/08_validate_outputs.py`.

## Overall Status: **PASS WITH WARNINGS (Pending CSA Target & Boundary Reconciliation)**

| # | Check | Status | Details |
|---:|---|---|---|
| 1 | Oromia-only study area | **PASS** | Non-Oromia rows: 0 |
| 2 | Unique primary keys | **PASS** | Duplicates: monthly=0, static=0, integrated=0 |
| 3 | Panel completeness & join cardinality | **PASS** | monthly=41,880, static=349, integrated=41,880 |
| 4 | Valid year/month fields | **PASS** | Years 2015–2024, Months 1–12 |
| 5 | Landsat missingness preserved (not zero-filled) | **PASS** | 1,527 missing NDVI rows (where valid_pixel_fraction == 0) |
| 6 | Corrected SoilGrids C:N ratio plausibility | **PASS** | Median 0-30 cm C:N ratio = 11.84 |
| 7 | CSA Crop Yield Target Availability | **WARNING** | CSA yield records not yet supplied; dataset is ready for CSA integration, NOT yet ready for yield model training. |
| 8 | Historical Boundary Reconciliation (2015-2024) | **WARNING** | Environmental data uses 2025 v04 boundaries (349 woredas); historical CSA woreda codes/names must be verified upon delivery. |

## Output Files Verified
- `data/processed/monthly/oromia_environmental_monthly.csv`: 41,880 rows × 65 columns
- `data/processed/static/oromia_soil_topography_static.csv`: 349 rows × 76 columns
- `data/processed/integrated/oromia_environmental_integrated.csv`: 41,880 rows × 135 columns