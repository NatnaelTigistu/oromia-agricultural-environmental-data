# Google Earth Engine (GEE) Extraction Scripts

This directory contains the Google Earth Engine JavaScript extraction scripts used to generate the woreda-level environmental datasets for **Oromia Regional State, Ethiopia (`adm1_pcode = ET04`, 349 woredas)** from `projects/ethiopia-crop-yield-research/assets/eth_admin3`.

## Included Scripts

| Category | Script | Version | Spatial Scale | Output Exports |
|---|---|---|---|---|
| CHIRPS Rainfall | [`chirps/chirps_v1.0_monthly_rainfall.js`](chirps/chirps_v1.0_monthly_rainfall.js) | `chirps v1.0 (2026-11-30)` | 5,566 m | `chirps_monthly_{2015..2024}.csv` |
| Landsat 8/9 Vegetation | [`landsat_8_9/landsat_v1.0_monthly_vegetation.js`](landsat_8_9/landsat_v1.0_monthly_vegetation.js) | `landsat v1.0 (2026-11-30)` | 30 m (cropland-masked) | `landsat_monthly_{2015..2024}_part{1..4}of4.csv` |
| Soil & Topography | [`soil_topography/soil_topography_v3.0_static.js`](soil_topography/soil_topography_v3.0_static.js) | `v3.0 (2026-11-29)` | 30 m (DEM), 250 m (SoilGrids) | `topo_woreda_part{1..8}of8.csv`, `soil_woreda_part{1..8}of8.csv` |

> **Note on `chirps_v1.0_monthly_rainfall.js`:** The preserved script file has `var MODE = 'TEST';` at the top; production exports were generated with `MODE = 'PRODUCTION'` (12 months × 10 years × 349 woredas = 41,880 rows).

## External / Not-Included Extraction Scripts

The following GEE extraction scripts were run externally and their source `.js` files are **not** included in this repository:

1. **TerraClimate & ERA5-Land Monthly Climate** (`data/raw/climate/terraclimate_woreda_monthly_2015_2024.csv` and `era5land_woreda_monthly_2015_2024.csv`) — extracted from `IDAHO_EPSCOR/TERRACLIMATE` and `ECMWF/ERA5_LAND/MONTHLY_AGGR` in GEE; documented in `data/raw/climate/README.md`.
2. **iSDAsoil 30 m Extractable Nutrients** (`data/raw/soil_topography/isda_nutrients_woreda_static.csv`) — extracted from `ISDASOIL/Africa/v1/*` (`v2.0 (2026-11-28)`); documented in `data/raw/soil_topography/README.md`.

In accordance with scientific transparency standards, placeholder or reconstructed historical GEE scripts are not fabricated here.
