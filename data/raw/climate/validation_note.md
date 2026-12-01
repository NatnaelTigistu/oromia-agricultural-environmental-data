# Validation note - Oromia TerraClimate and ERA5-Land monthly climate


**Overall: ALL CHECKS PASSED**
Folder checked: `GEE`  |  mode: FULL (349 woredas x 120 months)

## terraclimate

Files merged (4): terraclimate_woreda_monthly_2015_2024_part_01.csv, terraclimate_woreda_monthly_2015_2024_part_02.csv, terraclimate_woreda_monthly_2015_2024_part_03.csv, terraclimate_woreda_monthly_2015_2024_part_04.csv

Rows: 41880

- PASS: admin_code present and non-blank in every row
- PASS: admin_name present and non-blank in every row
- PASS: unique admin_code + year + month (duplicates: 0)
- PASS: each admin_code has exactly one admin_name
- PASS: 349 distinct woredas (expected 349)
- PASS: 41880 rows (expected 41880)
- PASS: every woreda has 120 months (min 120, max 120)
- PASS: years present: [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
- PASS: months 1-12 all present
- PASS: each woreda is in exactly one spatial part (or files are not partitioned)
- INFO: spatial parts found: ['part_01', 'part_02', 'part_03', 'part_04']

### Missingness (null count per column; nulls are kept, never zero-filled)

- tc_tmmn_c: 0 null (0.00%)
- tc_tmmx_c: 0 null (0.00%)
- tc_tmean_c: 0 null (0.00%)
- tc_aet_mm: 0 null (0.00%)
- tc_pet_mm: 0 null (0.00%)
- tc_def_mm: 0 null (0.00%)
- tc_soil_mm: 0 null (0.00%)
- tc_vpd_kpa: 0 null (0.00%)
- tc_vap_kpa: 0 null (0.00%)
- tc_vs_ms: 0 null (0.00%)
- tc_srad_wm2: 0 null (0.00%)
- tc_pdsi: 0 null (0.00%)
- tc_pr_mm: 0 null (0.00%)
- centroid_fallback: 0 null (0.00%)
- rows using centroid fallback (>0 bands): 0 in 0 woredas

### Value ranges (observed min / max vs. plausible range)

- PASS: tc_tmmn_c: min 1.230, max 22.714 (plausible -5 to 30; outside: 0)
- PASS: tc_tmmx_c: min 15.180, max 38.233 (plausible 5 to 45; outside: 0)
- PASS: tc_tmean_c: min 9.345, max 30.083 (plausible 0 to 38; outside: 0)
- PASS: tc_aet_mm: min 0.000, max 162.764 (plausible 0 to 400; outside: 0)
- PASS: tc_pet_mm: min 65.948, max 214.761 (plausible 0 to 400; outside: 0)
- PASS: tc_def_mm: min 0.000, max 203.419 (plausible 0 to 400; outside: 0)
- PASS: tc_soil_mm: min 0.400, max 343.445 (plausible 0 to 1000; outside: 0)
- PASS: tc_vpd_kpa: min 0.065, max 3.690 (plausible 0 to 6; outside: 0)
- PASS: tc_vap_kpa: min 0.541, max 2.472 (plausible 0 to 4; outside: 0)
- PASS: tc_vs_ms: min 0.236, max 5.975 (plausible 0 to 10; outside: 0)
- PASS: tc_srad_wm2: min 111.646, max 307.205 (plausible 50 to 400; outside: 0)
- PASS: tc_pdsi: min -9.526, max 7.977 (plausible -10 to 10; outside: 0)
- PASS: tc_pr_mm: min 0.000, max 501.000 (plausible 0 to 800; outside: 0)
- PASS: tmmn <= tmmx everywhere
- PASS: tmean equals (tmmn + tmmx) / 2

## era5land

Files merged (4): era5land_woreda_monthly_2015_2024_part_01.csv, era5land_woreda_monthly_2015_2024_part_02.csv, era5land_woreda_monthly_2015_2024_part_03.csv, era5land_woreda_monthly_2015_2024_part_04.csv

Rows: 41880

- PASS: admin_code present and non-blank in every row
- PASS: admin_name present and non-blank in every row
- PASS: unique admin_code + year + month (duplicates: 0)
- PASS: each admin_code has exactly one admin_name
- PASS: 349 distinct woredas (expected 349)
- PASS: 41880 rows (expected 41880)
- PASS: every woreda has 120 months (min 120, max 120)
- PASS: years present: [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
- PASS: months 1-12 all present
- PASS: each woreda is in exactly one spatial part (or files are not partitioned)
- INFO: spatial parts found: ['part_01', 'part_02', 'part_03', 'part_04']

### Missingness (null count per column; nulls are kept, never zero-filled)

- era5_t2m_mean_c: 0 null (0.00%)
- era5_t2m_min_c: 0 null (0.00%)
- era5_t2m_max_c: 0 null (0.00%)
- era5_td2m_mean_c: 0 null (0.00%)
- era5_td2m_min_c: 0 null (0.00%)
- era5_td2m_max_c: 0 null (0.00%)
- era5_rh_pct: 0 null (0.00%)
- era5_u10_ms: 0 null (0.00%)
- era5_v10_ms: 0 null (0.00%)
- era5_wind_speed_ms: 0 null (0.00%)
- era5_surface_pressure_kpa: 0 null (0.00%)
- era5_ssrd_wm2: 0 null (0.00%)
- era5_pev_mm: 0 null (0.00%)
- era5_precip_mm: 0 null (0.00%)
- era5_wind_dir_deg: 0 null (0.00%)
- centroid_fallback: 0 null (0.00%)
- rows using centroid fallback (>0 bands): 0 in 0 woredas

### Value ranges (observed min / max vs. plausible range)

- PASS: era5_t2m_mean_c: min 10.084, max 29.524 (plausible 0 to 38; outside: 0)
- PASS: era5_t2m_min_c: min -0.770, max 22.279 (plausible -5 to 35; outside: 0)
- PASS: era5_t2m_max_c: min 15.485, max 38.447 (plausible 5 to 50; outside: 0)
- PASS: era5_td2m_mean_c: min -5.942, max 19.445 (plausible -12 to 28; outside: 0)
- PASS: era5_td2m_min_c: min -23.519, max 16.515 (plausible -25 to 28; outside: 0)
- PASS: era5_td2m_max_c: min 3.593, max 22.725 (plausible -5 to 30; outside: 0)
- PASS: era5_rh_pct: min 18.306, max 93.165 (plausible 0 to 100; outside: 0)
- PASS: era5_u10_ms: min -4.560, max 3.218 (plausible -15 to 15; outside: 0)
- PASS: era5_v10_ms: min -4.596, max 5.135 (plausible -15 to 15; outside: 0)
- PASS: era5_wind_speed_ms: min 0.019, max 5.568 (plausible 0 to 15; outside: 0)
- PASS: era5_surface_pressure_kpa: min 70.732, max 91.185 (plausible 50 to 105; outside: 0)
- PASS: era5_ssrd_wm2: min 98.098, max 307.829 (plausible 50 to 400; outside: 0)
- WARN: era5_pev_mm: min 86.302, max 1139.435 (plausible 0 to 400; outside: 2815). ERA5-Land potential evaporation has documented vegetation-related problems; low trust, prefer tc_pet_mm as the PET feature (woredas affected: 75)
- WARN: era5_precip_mm: min 0.020, max 1936.493 (plausible 0 to 800; outside: 168). QC-only rainfall; ERA5-Land is known to run wet over highlands; compare with CHIRPS (woredas affected: 27)
- PASS: era5_wind_dir_deg: min 0.002, max 359.993 (plausible 0 to 360; outside: 0)
- PASS: t2m_min <= t2m_max everywhere
- PASS: dewpoint <= air temperature (monthly means)
- PASS: era5_wind_dir_deg matches atan2(-u,-v) (max angular diff 0.000 deg)
- PASS: era5_wind_speed_ms >= sqrt(u^2+v^2) of the woreda-mean components
