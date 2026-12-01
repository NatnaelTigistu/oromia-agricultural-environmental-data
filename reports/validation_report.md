# Final Validation Report

Generated and executed by `scripts/validation/08_validate_outputs.py`.

## Overall Status: **ALL AUTOMATED CHECKS PASSED (2 Scientific Warnings Pending External Data)**

| # | Validation Test | Status | Details |
|---:|---|---|---|
| 1 | Monthly primary-key uniqueness (adm3_pcode, year, month) | **PASS** | Duplicates=0, Null key cells=0 |
| 2 | Static primary-key uniqueness (adm3_pcode) | **PASS** | Duplicates=0, Null keys=0 |
| 3 | Expected 349 x 120 coverage | **PASS** | Monthly rows=41,880, Woredas=349, Months/woreda=120–120 |
| 4 | No unintended many-to-many joins | **PASS** | Exact 349-woreda alignment and 120:1 cardinality verified |
| 5 | Column uniqueness | **PASS** | Duplicate column names: monthly=0, static=0 |
| 6 | Source-prefix consistency | **PASS** | All dynamic sources prefixed (chirps_, tc_, era5_, landsat_); ambiguous cols=0 |
| 7 | Static feature consistency across months | **PASS** | Checked 70 static columns across 120 months/woreda; inconsistent=0 |
| 8 | Missingness status consistency | **PASS** | chirps_rain_intensity_status match=True, landsat_obs_status match=True |
| 9 | SoilGrids Nitrogen Unit Audit | **WARNING** | Provisional /1000 working correction applied (C:N=10.6–12.4); pending live GEE asset metadata verification. |
| 10 | CSA Yield Target & Historical Boundaries | **WARNING** | CSA yield records not yet supplied; 2025 eth_admin3 v04 boundaries require historical crosswalk before joining. |

## Verified Output Dimensions
- Canonical Master Dataset (`data/processed/monthly/oromia_environmental_monthly.csv`): **41,880 rows × 137 columns**
- Independent Static Reference (`data/processed/static/oromia_soil_topography_static.csv`): **349 rows × 76 columns**