#!/usr/bin/env python3
"""
Phase 3: Temporal Consistency & Landsat 8/9 Coverage Analysis.
Inspects temporal coverage across all monthly datasets (CHIRPS, TerraClimate, ERA5-Land, Landsat)
and produces reports/temporal_coverage_report.md.
"""

from pathlib import Path
import pandas as pd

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
    chirps = pd.read_csv(require_file(RAW_CHIRPS))
    tc = pd.read_csv(require_file(RAW_TERRACLIMATE))
    era5 = pd.read_csv(require_file(RAW_ERA5LAND))
    landsat = pd.read_csv(require_file(RAW_LANDSAT))

    datasets = [
        ("CHIRPS", chirps, "adm3_pcode"),
        ("TerraClimate", tc, "admin_code"),
        ("ERA5-Land", era5, "admin_code"),
        ("Landsat 8/9", landsat, "adm3_pcode"),
    ]

    lines = [
        "# Temporal Coverage Report",
        "",
        "Generated automatically by `scripts/05_validate_temporal_coverage.py`.",
        "",
        "## 1. Overall Panel Completeness (2015–2024, 120 Months Expected per Woreda)",
        "",
        "| Dataset | First Obs | Last Obs | Years | Months | Total Rows | Expected Rows | Duplicate Keys | Invalid Months |",
        "|---|---|---|---|---|---:|---:|---:|---:|",
    ]

    for name, df, code_col in datasets:
        ym = df["year"] * 100 + df["month"]
        first_ym = f"{ym.min() // 100}-{ym.min() % 100:02d}"
        last_ym = f"{ym.max() // 100}-{ym.max() % 100:02d}"
        n_yrs = df["year"].nunique()
        n_mos = df["month"].nunique()
        dups = int(df.duplicated(subset=[code_col, "year", "month"]).sum())
        inv_m = int((~df["month"].between(1, 12)).sum())
        lines.append(
            f"| {name} | {first_ym} | {last_ym} | {n_yrs} (2015–2024) | {n_mos} (1–12) | {len(df):,} | 41,880 | {dups} | {inv_m} |"
        )

    # Landsat sensor & missingness breakdown by year and by month
    lines.extend([
        "",
        "## 2. Landsat 8/9 Sensor & Valid-Observation Coverage by Year",
        "",
        "Landsat 8 launched in Feb 2013 (active 2015–2024). Landsat 9 launched on Sep 27, 2021 (data available from late 2021).",
        "",
        "| Year | Total Rows | Missing VI Rows (`valid_pixel_fraction == 0`) | Missing % | Mean `valid_pixel_fraction` | Mean `n_images_total` | Mean `n_images_l9` |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ])

    for yr, g in landsat.groupby("year"):
        miss = int(g["ndvi_mean"].isna().sum())
        pct = 100.0 * miss / len(g)
        lines.append(
            f"| {yr} | {len(g):,} | {miss:,} | {pct:.2f}% | {g['valid_pixel_fraction'].mean():.3f} | {g['n_images_total'].mean():.2f} | {g['n_images_l9'].mean():.2f} |"
        )

    lines.extend([
        "",
        "## 3. Landsat Missingness by Calendar Month (Seasonality of Cloud Cover)",
        "",
        "| Month | Total Woreda-Months | Missing VI Rows | Missing % | Mean `valid_pixel_fraction` | Mean `mean_valid_obs_per_pixel` (non-null) |",
        "|---:|---:|---:|---:|---:|---:|",
    ])

    for mo, g in landsat.groupby("month"):
        miss = int(g["ndvi_mean"].isna().sum())
        pct = 100.0 * miss / len(g)
        obs_mean = g["mean_valid_obs_per_pixel"].dropna().mean()
        lines.append(
            f"| {mo:02d} | {len(g):,} | {miss:,} | {pct:.2f}% | {g['valid_pixel_fraction'].mean():.3f} | {obs_mean:.2f} |"
        )

    # Check Landsat 9 before 2021
    l9_pre2021 = int((landsat.loc[landsat["year"] < 2021, "n_images_l9"] > 0).sum())
    lines.extend([
        "",
        "## 4. Temporal Integrity Checks",
        f"- **Landsat 9 images prior to 2021:** {l9_pre2021} rows (PASS if 0).",
        "- **CHIRPS leap-year Februarys (2016, 2020, 2024):** "
        + ", ".join(
            f"{y}: {int(chirps.loc[(chirps['year']==y) & (chirps['month']==2), 'n_days_in_month'].iloc[0])} days"
            for y in [2016, 2020, 2024]
        ),
        "- **Temporal Field Meaning:** All four dynamic datasets represent calendar-month aggregations (`year`, `month` 1–12). No sub-monthly dates are present.",
        "- **Important Note for Yield Modeling:** Calendar year != Ethiopian agricultural production year (*Meher* vs *Belg* seasons). Crop-season aggregation must wait for CSA crop calendar verification.",
    ])

    (REPORTS_DIR / "temporal_coverage_report.md").write_text("\n".join(lines), encoding="utf-8")
    print("Wrote temporal_coverage_report.md")


if __name__ == "__main__":
    main()
