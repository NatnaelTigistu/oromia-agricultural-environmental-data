# Geographic Consistency Report

Generated automatically by `scripts/04_validate_geography.py`.

## 1. Administrative Level & Study Area
- **Target Region:** Oromia (`adm1_pcode = ET04`, `adm1_name = Oromia`)
- **Administrative Level:** Admin Level 3 (Woreda), grouped into Admin Level 2 (Zones)
- **Reference Boundary Asset:** `eth_admin3` (HDX/OCHA COD-AB v04, valid 2025-01-01, filtered to `adm1_name == 'Oromia'`)
- **Total Woredas:** 349
- **Total Zones (`adm2_name`):** 22
- **Non-Oromia Records:** 0

## 2. Cross-Dataset Key & Name Alignment

| Dataset | Unique `adm3_pcode` | Exact Code Match w/ Ref | Exact `adm3_name` Match | Exact `adm2_name` Match |
|---|---:|---|---|---|
| `chirps` | 349 | PASS (349/349) | PASS (0 diffs) | PASS (0 diffs) |
| `landsat` | 349 | PASS (349/349) | PASS (0 diffs) | PASS (0 diffs) |
| `terraclimate` | 349 | PASS (349/349) | PASS (0 diffs) | PASS (0 diffs) |
| `era5land` | 349 | PASS (349/349) | PASS (0 diffs) | PASS (0 diffs) |

## 3. Duplicate / Ambiguous Woreda Names
- **Unique `adm3_pcode` count:** 349
- **Unique `adm3_name` count:** 349
- **Ambiguous names:** 0 (all 349 `adm3_name` values are unique in this dataset, though `adm3_pcode` MUST still be used as the join key).

## 4. Boundary & Reliability Caveats
- **18 Contested Features Excluded:** Per `TerraClimate_ERA5Land/README.md`, `eth_admin3` contains 18 additional features labelled `Contested` that were excluded when filtering `adm1_name == 'Oromia'`.
- **Current Boundaries Applied Retrospectively:** Boundary version v04 (valid 2025-01-01) is applied across 2015–2024. Historical CSA records from 2015–2023 may use earlier woreda splits or zone/woreda boundaries (e.g., East Bale, East Borena, or newly split woredas), requiring careful reconciliation before joining.
- **Small Urban Woredas (`small_area_flag == True`):** 11 woredas have `area_km2 < 15 km²` (min `3.03 km²`).
- **Low-Cropland Woredas (`low_crop_flag == True`):** 26 woredas have `cropland_fraction < 0.05`.

## 5. Zone (`adm2_name`) Summary

| Zone (`adm2_name`) | `adm2_pcode` | Woredas | Total Area (km²) |
|---|---|---:|---:|
| Arsi | `ET0408` | 28 | 20,715.9 |
| Bale | `ET0411` | 12 | 20,729.8 |
| Borena | `ET0412` | 11 | 31,621.0 |
| Buno Bedele | `ET0416` | 10 | 6,092.1 |
| East Bale | `ET0421` | 7 | 25,400.6 |
| East Borena | `ET0422` | 9 | 29,183.2 |
| East Hararge | `ET0410` | 24 | 25,036.8 |
| East Shewa | `ET0407` | 16 | 10,138.2 |
| East Wellega | `ET0402` | 18 | 13,724.5 |
| Guji | `ET0414` | 14 | 9,753.1 |
| Horo Gudru Wellega | `ET0419` | 13 | 8,200.3 |
| Ilu Aba Bora | `ET0403` | 14 | 10,061.4 |
| Jimma | `ET0404` | 22 | 18,384.8 |
| Kelem Wellega | `ET0418` | 12 | 9,705.5 |
| North Shewa (OR) | `ET0406` | 21 | 10,805.0 |
| Shager City | `ET0420` | 12 | 1,506.4 |
| South West Shewa | `ET0413` | 13 | 6,264.3 |
| West Arsi | `ET0417` | 17 | 12,632.2 |
| West Guji | `ET0415` | 11 | 9,649.2 |
| West Hararge | `ET0409` | 17 | 17,592.6 |
| West Shewa | `ET0405` | 25 | 14,766.7 |
| West Wellega | `ET0401` | 23 | 12,443.8 |