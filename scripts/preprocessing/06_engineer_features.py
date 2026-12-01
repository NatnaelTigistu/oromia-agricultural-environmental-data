#!/usr/bin/env python3
"""
Phase 6: Feature Engineering & Feature Selection Report.
Reads cleaned intermediate datasets, engineers scientifically justified monthly and
static features without fabricating missing data or collapsing temporal granularity,
and writes:
  - data/intermediate/engineered_monthly_features.csv
  - data/intermediate/engineered_static_features.csv
  - reports/feature_selection_report.md
"""

from pathlib import Path
import pandas as pd
import numpy as np

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from scripts.paths import (
    PROJECT_DIR, RAW_DIR, INTER_DIR, PROC_DIR, MONTHLY_DIR, STATIC_DIR,
    INTEGRATED_DIR, REPORTS_DIR, FIG_DIR, CSA_DIR,
    RAW_CHIRPS, RAW_TERRACLIMATE, RAW_ERA5LAND, RAW_LANDSAT, RAW_SOIL_TOPO,
    ensure_dirs, require_file, get_logger,
)

ensure_dirs()


def main():
    chirps = pd.read_csv(INTER_DIR / "cleaned_chirps.csv")
    climate = pd.read_csv(INTER_DIR / "cleaned_climate.csv")
    landsat = pd.read_csv(INTER_DIR / "cleaned_landsat_vegetation.csv")
    soil = pd.read_csv(INTER_DIR / "cleaned_soil_topography.csv")

    # --- 1. Monthly Engineered Features ---
    m = chirps[["adm3_pcode", "year", "month", "chirps_total_mm", "chirps_rainy_days"]].merge(
        climate[["adm3_pcode", "year", "month", "tc_tmmn_c", "tc_tmmx_c", "era5_t2m_min_c", "era5_t2m_max_c"]],
        on=["adm3_pcode", "year", "month"],
        how="inner",
    ).merge(
        landsat[["adm3_pcode", "year", "month", "landsat_ndvi_mean", "landsat_ndvi_max_mean", "landsat_n_images_l9"]],
        on=["adm3_pcode", "year", "month"],
        how="inner",
    )

    # Diurnal temperature ranges
    m["tc_diurnal_temp_range_c"] = m["tc_tmmx_c"] - m["tc_tmmn_c"]
    m["era5_diurnal_temp_range_c"] = m["era5_t2m_max_c"] - m["era5_t2m_min_c"]

    # Rainfall intensity (mm per rainy day, only when rainy_days >= 0.5 to avoid blow-up)
    m["chirps_rain_intensity_mm_day"] = np.where(
        m["chirps_rainy_days"] >= 0.5,
        m["chirps_total_mm"] / m["chirps_rainy_days"],
        np.nan,
    )
    m["chirps_rain_intensity_status"] = np.select(
        [
            m["chirps_rainy_days"].isna() | m["chirps_total_mm"].isna(),
            m["chirps_rainy_days"] == 0,
            (m["chirps_rainy_days"] > 0) & (m["chirps_rainy_days"] < 0.5),
            m["chirps_rainy_days"] >= 0.5,
        ],
        ["missing_source_data", "no_rainy_days", "trace_rainfall", "valid"],
        default="missing_source_data",
    )

    # 2015-2024 climatological monthly rainfall anomaly per woreda-month
    clim_stats = m.groupby(["adm3_pcode", "month"])["chirps_total_mm"].agg(
        _clim_mean="mean", _clim_std="std"
    ).reset_index()
    m = m.merge(clim_stats, on=["adm3_pcode", "month"], how="left")
    m["chirps_monthly_anomaly_mm"] = m["chirps_total_mm"] - m["_clim_mean"]
    m["chirps_monthly_z_anomaly"] = np.where(
        m["_clim_std"] > 1e-6,
        m["chirps_monthly_anomaly_mm"] / m["_clim_std"],
        np.nan,
    )

    # Landsat derived indicators & explicit observation status
    m["landsat_l9_active_flag"] = m["landsat_n_images_l9"] > 0
    m["landsat_ndvi_spread"] = m["landsat_ndvi_max_mean"] - m["landsat_ndvi_mean"]
    vpf = landsat.set_index(["adm3_pcode", "year", "month"])["landsat_valid_pixel_fraction"]
    m = m.merge(vpf.reset_index().rename(columns={"landsat_valid_pixel_fraction": "_vpf"}), on=["adm3_pcode", "year", "month"], how="left")
    m["landsat_obs_status"] = np.select(
        [
            m["_vpf"].isna(),
            m["_vpf"] == 0.0,
            (m["_vpf"] > 0.0) & (m["_vpf"] < 0.25),
            m["_vpf"] >= 0.25,
        ],
        ["missing_source_data", "cloud_masked_unavailable", "valid_low_coverage", "valid_adequate"],
        default="missing_source_data",
    )

    derived_monthly_cols = [
        "adm3_pcode", "year", "month",
        "tc_diurnal_temp_range_c", "era5_diurnal_temp_range_c",
        "chirps_rain_intensity_mm_day", "chirps_rain_intensity_status",
        "chirps_monthly_anomaly_mm", "chirps_monthly_z_anomaly",
        "landsat_l9_active_flag", "landsat_ndvi_spread", "landsat_obs_status",
    ]
    m[derived_monthly_cols].to_csv(INTER_DIR / "engineered_monthly_features.csv", index=False)

    # --- 2. Static Topsoil (0-30 cm) Thickness-Weighted Summaries ---
    # Weights: 0-5 cm (5), 5-15 cm (10), 15-30 cm (15) -> sum = 30 cm
    props = [
        ("soc", "gkg"),
        ("phh2o", "ph"),
        ("clay", "pct"),
        ("sand", "pct"),
        ("silt", "pct"),
        ("nitrogen", "gkg"),
        ("cec", "cmolckg"),
        ("bdod", "kgdm3"),
    ]
    s_out = soil[["adm3_pcode"]].copy()
    for prop, unit in props:
        c1 = f"{prop}_0_5cm_{unit}"
        c2 = f"{prop}_5_15cm_{unit}"
        c3 = f"{prop}_15_30cm_{unit}"
        s_out[f"{prop}_0_30cm_{unit}"] = (5.0 * soil[c1] + 10.0 * soil[c2] + 15.0 * soil[c3]) / 30.0

    s_out["cn_ratio_0_30cm"] = s_out["soc_0_30cm_gkg"] / s_out["nitrogen_0_30cm_gkg"]
    s_out.to_csv(INTER_DIR / "engineered_static_features.csv", index=False)

    # --- 3. Feature Selection & Engineering Report ---
    lines = [
        "# Feature Selection & Engineering Report",
        "",
        "Generated automatically by `scripts/06_engineer_features.py`.",
        "",
        "## 1. Feature Categories Summary",
        "- **Retained Source Features:** All physically valid CHIRPS, TerraClimate, ERA5-Land, Landsat 8/9, Copernicus DEM, SoilGrids 250 m (using corrected nitrogen), and iSDAsoil 30 m variables.",
        "- **Excluded Features:**",
        "  - `nitrogen_0_5cm_gkg`, `nitrogen_5_15cm_gkg`, `nitrogen_15_30cm_gkg`, `nitrogen_30_60cm_gkg` (raw SoilGrids exports): **Excluded** due to confirmed 10× scale error; replaced by `nitrogen_*_gkg_corrected` (renamed cleanly to `nitrogen_*_gkg` in processed outputs).",
        "  - Constant provenance/metadata columns (`rain_thresh_mm`, `window_days`, `chirps_scale_m`, `centroid_fallback`, `scale_m`, `crop_only`, `topo_scale_m`, `soil_scale_m`, `script_version`, `isda_source`, `isda_weighting`): **Excluded** from analytical tables (documented in metadata).",
        "- **Flagged Low-Trust / QC-Only Features (Retained with Flags for Sensitivity Analysis):**",
        "  - `tc_pr_mm`, `era5_precip_mm`: QC-only precipitation (CHIRPS is primary).",
        "  - `era5_pev_mm`: Known vegetation-related overestimation (>400 mm in 6.7% of rows); `tc_pet_mm` is primary PET.",
        "  - `era5_wind_speed_ms`, `era5_wind_dir_deg`: Resultant wind from monthly-mean components; `tc_vs_ms` is primary wind speed.",
        "  - `aspect_mean`, `aspect_crop_mean`: Circular degrees (0–360); prefer `northness_*` and `eastness_*` for linear/tree models.",
        "- **Deferred Features (Not Yet Created):**",
        "  - Crop-season aggregates (e.g., *Meher* June–September rainfall, peak NDVI, GDD): **Deferred** until CSA yield data and crop-specific calendars are obtained.",
        "",
        "## 2. Derived Features Added",
        "",
        "| Feature | Grain | Formula | Scientific Relevance |",
        "|---|---|---|---|",
        "| `tc_diurnal_temp_range_c` | Monthly | `tc_tmmx_c - tc_tmmn_c` | Diurnal temperature amplitude affecting crop respiration and heat stress |",
        "| `era5_diurnal_temp_range_c` | Monthly | `era5_t2m_max_c - era5_t2m_min_c` | Secondary diurnal temperature range from ERA5-Land |",
        "| `chirps_rain_intensity_mm_day` | Monthly | `chirps_total_mm / chirps_rainy_days` (if `rainy_days >= 0.5`) | Distinguishes heavy downpours from well-distributed rain |",
        "| `chirps_monthly_anomaly_mm` | Monthly | `chirps_total_mm - mean_2015_2024(woreda, month)` | Moisture surplus/deficit relative to 10-year local monthly climatology |",
        "| `chirps_monthly_z_anomaly` | Monthly | `(chirps_total_mm - mean) / std` | Standardized rainfall anomaly (SPI-like monthly index) |",
        "| `landsat_l9_active_flag` | Monthly | `landsat_n_images_l9 > 0` | Tracks Landsat 9 availability (late 2021 onward) |",
        "| `landsat_ndvi_spread` | Monthly | `landsat_ndvi_max_mean - landsat_ndvi_mean` | Within-month greenness range / peak-to-mean contrast |",
        "| `*_0_30cm_*` (8 soil props) | Static | `(5*v_0_5 + 10*v_5_15 + 15*v_15_30) / 30` | Thickness-weighted 0–30 cm topsoil root-zone summary |",
        "| `cn_ratio_0_30cm` | Static | `soc_0_30cm_gkg / nitrogen_0_30cm_gkg` | Topsoil carbon-to-nitrogen ratio (organic matter quality) |",
    ]
    (REPORTS_DIR / "feature_selection_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Engineered monthly: {m[derived_monthly_cols].shape}, static: {s_out.shape}")


if __name__ == "__main__":
    main()
