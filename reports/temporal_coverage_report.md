# Temporal Coverage Report

Generated automatically by `scripts/05_validate_temporal_coverage.py`.

## 1. Overall Panel Completeness (2015–2024, 120 Months Expected per Woreda)

| Dataset | First Obs | Last Obs | Years | Months | Total Rows | Expected Rows | Duplicate Keys | Invalid Months |
|---|---|---|---|---|---:|---:|---:|---:|
| CHIRPS | 2015-01 | 2024-12 | 10 (2015–2024) | 12 (1–12) | 41,880 | 41,880 | 0 | 0 |
| TerraClimate | 2015-01 | 2024-12 | 10 (2015–2024) | 12 (1–12) | 41,880 | 41,880 | 0 | 0 |
| ERA5-Land | 2015-01 | 2024-12 | 10 (2015–2024) | 12 (1–12) | 41,880 | 41,880 | 0 | 0 |
| Landsat 8/9 | 2015-01 | 2024-12 | 10 (2015–2024) | 12 (1–12) | 41,880 | 41,880 | 0 | 0 |

## 2. Landsat 8/9 Sensor & Valid-Observation Coverage by Year

Landsat 8 launched in Feb 2013 (active 2015–2024). Landsat 9 launched on Sep 27, 2021 (data available from late 2021).

| Year | Total Rows | Missing VI Rows (`valid_pixel_fraction == 0`) | Missing % | Mean `valid_pixel_fraction` | Mean `n_images_total` | Mean `n_images_l9` |
|---:|---:|---:|---:|---:|---:|---:|
| 2015 | 4,188 | 108 | 2.58% | 0.784 | 42.77 | 0.00 |
| 2016 | 4,188 | 183 | 4.37% | 0.715 | 42.48 | 0.00 |
| 2017 | 4,188 | 164 | 3.92% | 0.725 | 43.71 | 0.00 |
| 2018 | 4,188 | 232 | 5.54% | 0.736 | 42.23 | 0.00 |
| 2019 | 4,188 | 151 | 3.61% | 0.696 | 42.48 | 0.00 |
| 2020 | 4,188 | 265 | 6.33% | 0.670 | 41.75 | 0.00 |
| 2021 | 4,188 | 272 | 6.49% | 0.761 | 47.07 | 5.79 |
| 2022 | 4,188 | 47 | 1.12% | 0.861 | 83.01 | 40.50 |
| 2023 | 4,188 | 51 | 1.22% | 0.854 | 84.78 | 42.82 |
| 2024 | 4,188 | 54 | 1.29% | 0.832 | 83.99 | 42.69 |

## 3. Landsat Missingness by Calendar Month (Seasonality of Cloud Cover)

| Month | Total Woreda-Months | Missing VI Rows | Missing % | Mean `valid_pixel_fraction` | Mean `mean_valid_obs_per_pixel` (non-null) |
|---:|---:|---:|---:|---:|---:|
| 01 | 3,490 | 2 | 0.06% | 0.980 | 2.75 |
| 02 | 3,490 | 38 | 1.09% | 0.930 | 2.46 |
| 03 | 3,490 | 17 | 0.49% | 0.930 | 2.29 |
| 04 | 3,490 | 75 | 2.15% | 0.756 | 1.86 |
| 05 | 3,490 | 71 | 2.03% | 0.749 | 1.95 |
| 06 | 3,490 | 195 | 5.59% | 0.648 | 1.72 |
| 07 | 3,490 | 595 | 17.05% | 0.429 | 1.42 |
| 08 | 3,490 | 387 | 11.09% | 0.470 | 1.45 |
| 09 | 3,490 | 74 | 2.12% | 0.664 | 1.62 |
| 10 | 3,490 | 63 | 1.81% | 0.761 | 1.93 |
| 11 | 3,490 | 6 | 0.17% | 0.890 | 2.28 |
| 12 | 3,490 | 4 | 0.11% | 0.953 | 2.91 |

## 4. Temporal Integrity Checks
- **Landsat 9 images prior to 2021:** 0 rows (PASS if 0).
- **CHIRPS leap-year Februarys (2016, 2020, 2024):** 2016: 29 days, 2020: 29 days, 2024: 29 days
- **Temporal Field Meaning:** All four dynamic datasets represent calendar-month aggregations (`year`, `month` 1–12). No sub-monthly dates are present.
- **Important Note for Yield Modeling:** Calendar year != Ethiopian agricultural production year (*Meher* vs *Belg* seasons). Crop-season aggregation must wait for CSA crop calendar verification.