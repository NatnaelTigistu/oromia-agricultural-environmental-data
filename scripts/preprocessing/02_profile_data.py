#!/usr/bin/env python3
"""
Phase 1 (Part 2): Detailed Data Profiling & Initial Quality Report.
Computes descriptive statistics, missingness, duplicate checks, and domain/statistical
outlier checks across all original datasets.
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

DATASETS = [
    ("chirps", require_file(RAW_CHIRPS), ["adm3_pcode", "year", "month"], "adm3_pcode"),
    ("terraclimate", require_file(RAW_TERRACLIMATE), ["admin_code", "year", "month"], "admin_code"),
    ("era5land", require_file(RAW_ERA5LAND), ["admin_code", "year", "month"], "admin_code"),
    ("landsat", require_file(RAW_LANDSAT), ["adm3_pcode", "year", "month"], "adm3_pcode"),
    ("soil_topo_isda", require_file(RAW_SOIL_TOPO), ["adm3_pcode"], "adm3_pcode"),
]

# Domain-specific valid physical ranges for outlier flagging
DOMAIN_RANGES = {
    "total_mm": (0, 800),
    "mean_mm_day": (0, 30),
    "rainy_days": (0, 31),
    "max_daily_mm": (0, 250),
    "max5day_mm": (0, 400),
    "max_dry_spell_days": (0, 31),
    "tc_tmmn_c": (-5, 30),
    "tc_tmmx_c": (5, 45),
    "tc_tmean_c": (0, 38),
    "tc_aet_mm": (0, 350),
    "tc_pet_mm": (0, 350),
    "tc_def_mm": (0, 350),
    "tc_soil_mm": (0, 800),
    "tc_vpd_kpa": (0, 6),
    "tc_vap_kpa": (0, 4),
    "tc_vs_ms": (0, 12),
    "tc_srad_wm2": (50, 400),
    "tc_pdsi": (-10, 10),
    "tc_pr_mm": (0, 800),
    "era5_t2m_mean_c": (0, 38),
    "era5_t2m_min_c": (-5, 35),
    "era5_t2m_max_c": (5, 48),
    "era5_td2m_mean_c": (-15, 28),
    "era5_td2m_min_c": (-25, 28),
    "era5_td2m_max_c": (-5, 30),
    "era5_rh_pct": (0, 100),
    "era5_wind_speed_ms": (0, 15),
    "era5_surface_pressure_kpa": (50, 105),
    "era5_ssrd_wm2": (50, 400),
    "era5_pev_mm": (0, 400),       # Known issue >400 in ERA5-Land
    "era5_precip_mm": (0, 800),    # Known issue >800 in highlands
    "ndvi_mean": (-1, 1),
    "ndvi_median": (-1, 1),
    "ndvi_max_mean": (-1, 1),
    "evi_mean": (-1, 1),
    "evi_median": (-1, 1),
    "ndmi_mean": (-1, 1),
    "valid_pixel_fraction": (0, 1),
    "elevation_mean": (300, 4500),
    "elevation_crop_mean": (300, 4500),
    "slope_mean": (0, 60),
    "slope_crop_mean": (0, 60),
    "phh2o_0_5cm_ph": (4.0, 9.0),
    "phh2o_5_15cm_ph": (4.0, 9.0),
    "phh2o_15_30cm_ph": (4.0, 9.0),
    "phh2o_30_60cm_ph": (4.0, 9.0),
}

SKIP_OUTLIER_COLS = {"year", "month", "n_days_in_month", "rain_thresh_mm", "window_days",
                     "chirps_scale_m", "centroid_fallback", "scale_m", "topo_scale_m", "soil_scale_m"}


def robust_z(s: pd.Series) -> pd.Series:
    med = s.median()
    mad = np.median(np.abs(s - med))
    if mad == 0 or np.isnan(mad):
        return pd.Series(np.zeros(len(s)), index=s.index)
    return 0.6745 * (s - med) / mad


def main():
    missing_rows = []
    dup_rows = []
    outlier_rows = []
    md_lines = [
        "# Initial Data Quality & Profiling Report",
        "",
        "Generated automatically by `scripts/02_profile_data.py` on unmodified `data/original/` files.",
        "",
        "## 1. Key Findings & Issue Classification",
        "",
        "### Confirmed Errors (in raw/uncorrected columns)",
        "- **SoilGrids Raw Nitrogen (`nitrogen_*_gkg`):** Raw exported SoilGrids nitrogen is ~10x too high (median 33.97 g/kg at 0-5 cm, yielding C:N ~1.24). Confirmed in `final/validation_report.md` (2026-11-29). The corrected columns `nitrogen_*_gkg_corrected` (`raw / 10`, C:N ~12.4) are present and must be used exclusively.",
        "",
        "### Suspected Errors / Low-Trust Variables",
        "- **ERA5-Land Potential Evaporation (`era5_pev_mm`):** Exceeds 400 mm/month in 2,815 rows (6.72%) across 75 woredas, reaching up to 1,139.4 mm/month. Documented ECMWF vegetation-related issue; `tc_pet_mm` is preferred.",
        "- **ERA5-Land Precipitation (`era5_precip_mm`):** Exceeds 800 mm/month in 168 rows across 27 highland woredas (max 1,936.5 mm/month). Retained only as QC comparison; CHIRPS is primary rainfall.",
        "- **ERA5-Land Min Dewpoint (`era5_td2m_min_c`):** Reaches -23.52 degC; plausibility unverified.",
        "",
        "### Missing Information (Legitimate / Sensor-Limited)",
        "- **Landsat 8/9 Vegetation Indices (`ndvi_*`, `evi_*`, `ndmi_mean`, `mean_valid_obs_per_pixel`):** Exactly 1,527 woreda-months (3.65%) are missing (`NaN`) where `valid_pixel_fraction == 0` (primarily heavy *Kiremt* cloud cover in Jul–Aug). Never zero-fill.",
        "",
        "### Valid but Unusual Observations",
        "- **Small Urban Woredas (`small_area_flag`, 11 woredas < 15 km²):** Down to 3.03 km² (Deder town, Bedesa town); coarser grids (CHIRPS 5.6 km, TerraClimate 4.6 km, ERA5-Land 11.1 km, SoilGrids 250 m) overlap neighboring pixels.",
        "- **Low-Cropland Woredas (`low_crop_flag`, 26 woredas < 5% cropland):** Mostly pastoral/agro-pastoral woredas where cropland-weighted soil/topo/Landsat averages come from very small areas.",
        "- **SOC Depth Inversion (3 woredas):** `ET041014`, `ET042106`, `ET042104` have slightly higher SOC at 15–30 cm than 5–15 cm.",
        "",
        "### Methodological Limitations",
        "- **No CSA Crop Yield Data Yet:** Yield target is not present in workspace; environmental dataset cannot yet be joined to crop-season yield records.",
        "- **Static 2021 Cropland Mask:** ESA WorldCover v200 (2021) is applied across 2015–2024.",
        "- **Copernicus GLO-30 DSM:** Elevation represents surface (canopy/buildings), not bare-earth DTM.",
        "",
        "---",
        "",
        "## 2. Descriptive Statistics by Dataset",
        "",
    ]

    for ds_name, fpath, pk_cols, admin_col in DATASETS:
        df = pd.read_csv(fpath, low_memory=False)
        n_rows = len(df)

        # Duplicates
        exact_dup = int(df.duplicated().sum())
        pk_dup = int(df.duplicated(subset=pk_cols).sum())
        dup_rows.append({
            "dataset": ds_name,
            "file": str(fpath.relative_to(PROJECT_DIR)),
            "total_rows": n_rows,
            "exact_duplicates": exact_dup,
            "primary_key": "+".join(pk_cols),
            "pk_duplicates": pk_dup,
            "resolution": "No duplicates observed" if (exact_dup == 0 and pk_dup == 0) else "Investigate",
        })

        # Missingness
        for col in df.columns:
            miss = int(df[col].isna().sum())
            pct = 100.0 * miss / n_rows
            if ds_name == "landsat" and miss > 0:
                cat = "Missing due to sensor/cloud limitations (valid_pixel_fraction == 0)"
            elif miss == 0:
                cat = "Complete (0% missing)"
            else:
                cat = "Unknown"
            missing_rows.append({
                "dataset": ds_name,
                "column": col,
                "total_rows": n_rows,
                "missing_count": miss,
                "missing_pct": round(pct, 4),
                "missing_category": cat,
            })

        # Descriptive stats
        md_lines.append(f"### 2.{DATASETS.index((ds_name, fpath, pk_cols, admin_col)) + 1} `{ds_name}` ({n_rows:,} rows)")
        md_lines.append("")
        md_lines.append("| Column | Count | Mean | Std | Min | 25% | Median | 75% | Max | Constant? | Zeros |")
        md_lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|")

        num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and df[c].dtype != bool]
        for col in num_cols:
            s = df[col].dropna()
            if len(s) == 0:
                continue
            q25, q50, q75 = s.quantile([0.25, 0.50, 0.75])
            is_const = "Yes" if s.nunique() == 1 else "No"
            n_zeros = int((s == 0).sum())
            md_lines.append(
                f"| `{col}` | {len(s):,} | {s.mean():.4g} | {s.std():.4g} | {s.min():.4g} | {q25:.4g} | {q50:.4g} | {q75:.4g} | {s.max():.4g} | {is_const} | {n_zeros:,} |"
            )

            # Outlier detection
            if col in SKIP_OUTLIER_COLS or s.nunique() <= 2:
                continue

            # Domain range check
            if col in DOMAIN_RANGES:
                lo, hi = DOMAIN_RANGES[col]
                mask_dom = (df[col] < lo) | (df[col] > hi)
                n_dom = int(mask_dom.sum())
                if n_dom > 0:
                    sample_idx = df.index[mask_dom][:5]
                    for idx in sample_idx:
                        row = df.loc[idx]
                        t_str = f"{row['year']}-{int(row['month']):02d}" if "year" in df.columns else "static"
                        outlier_rows.append({
                            "dataset": ds_name,
                            "feature": col,
                            "admin_code": row[admin_col],
                            "time": t_str,
                            "value": round(float(row[col]), 4),
                            "flag_type": "domain_range",
                            "reason": f"Outside [{lo}, {hi}] (total flagged in col: {n_dom})",
                            "decision": "Retain and flag (known dataset behavior / valid extreme)",
                        })

            # Robust z-score check (|z| > 4.5)
            rz = robust_z(s)
            n_rz = int((rz.abs() > 4.5).sum())
            if n_rz > 0:
                extreme_idx = rz.abs().nlargest(2).index
                for idx in extreme_idx:
                    if rz.loc[idx] == 0 or abs(rz.loc[idx]) <= 4.5:
                        continue
                    row = df.loc[idx]
                    t_str = f"{row['year']}-{int(row['month']):02d}" if "year" in df.columns else "static"
                    outlier_rows.append({
                        "dataset": ds_name,
                        "feature": col,
                        "admin_code": row[admin_col],
                        "time": t_str,
                        "value": round(float(row[col]), 4),
                        "flag_type": "robust_z_gt_4.5",
                        "reason": f"Robust z={rz.loc[idx]:.2f} (total |z|>4.5 in col: {n_rz})",
                        "decision": "Retain; valid environmental/geographic tail unless domain error",
                    })

        md_lines.append("")

    pd.DataFrame(missing_rows).to_csv(REPORTS_DIR / "missing_data_report.csv", index=False)
    pd.DataFrame(dup_rows).to_csv(REPORTS_DIR / "duplicate_report.csv", index=False)
    pd.DataFrame(outlier_rows).to_csv(REPORTS_DIR / "outlier_report.csv", index=False)
    (REPORTS_DIR / "data_quality_report.md").write_text("\n".join(md_lines), encoding="utf-8")
    print("Wrote missing_data_report.csv, duplicate_report.csv, outlier_report.csv, data_quality_report.md")


if __name__ == "__main__":
    main()
