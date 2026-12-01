#!/usr/bin/env python3
"""
Phase 1: Input Inventory for Oromia Environmental Datasets.
Inspects all original CSV files in data/original/ without modifying them and
generates reports/initial_data_inventory.md.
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

INPUT_FILES = [
    {
        "name": "CHIRPS Monthly Rainfall",
        "path": require_file(RAW_CHIRPS),
        "source": "UCSB CHIRPS Daily v2.0 (UCSB-CHG/CHIRPS/DAILY via GEE)",
        "spatial_res": "~5.57 km (0.05 deg, 5566 m)",
        "temporal_res": "Monthly (aggregated from daily)",
        "grain": "1 row per administrative unit (adm3_pcode) x year x month",
        "key_cols": ["adm3_pcode", "year", "month"],
    },
    {
        "name": "TerraClimate Monthly Climate",
        "path": require_file(RAW_TERRACLIMATE),
        "source": "IDAHO_EPSCOR/TERRACLIMATE (via GEE)",
        "spatial_res": "~4.64 km (1/24 deg, 4638.3 m)",
        "temporal_res": "Monthly",
        "grain": "1 row per administrative unit (admin_code) x year x month",
        "key_cols": ["admin_code", "year", "month"],
    },
    {
        "name": "ERA5-Land Monthly Climate",
        "path": require_file(RAW_ERA5LAND),
        "source": "ECMWF/ERA5_LAND/MONTHLY_AGGR (via GEE)",
        "spatial_res": "~11.13 km (0.1 deg, 11132 m)",
        "temporal_res": "Monthly",
        "grain": "1 row per administrative unit (admin_code) x year x month",
        "key_cols": ["admin_code", "year", "month"],
    },
    {
        "name": "Landsat 8/9 Monthly Vegetation",
        "path": require_file(RAW_LANDSAT),
        "source": "USGS Landsat 8 & 9 Collection 2 Level 2 (LC08/C02/T1_L2, LC09/C02/T1_L2 via GEE)",
        "spatial_res": "30 m (cropland-masked using ESA WorldCover v200 class 40)",
        "temporal_res": "Monthly",
        "grain": "1 row per administrative unit (adm3_pcode) x year x month",
        "key_cols": ["adm3_pcode", "year", "month"],
    },
    {
        "name": "Soil & Topography Static (Combined with iSDAsoil)",
        "path": require_file(RAW_SOIL_TOPO),
        "source": "Copernicus DEM GLO-30 (30 m), SoilGrids 250 m v2.0, iSDAsoil 30 m, ESA WorldCover v200 (10 m)",
        "spatial_res": "30 m (DEM, iSDAsoil), 250 m (SoilGrids), 10 m (WorldCover cropland mask)",
        "temporal_res": "Static (time-invariant)",
        "grain": "1 row per administrative unit (adm3_pcode)",
        "key_cols": ["adm3_pcode"],
    },
]


def detect_admin_col(df: pd.DataFrame) -> str | None:
    for c in ["adm3_pcode", "admin_code"]:
        if c in df.columns:
            return c
    return None


def main():
    lines = [
        "# Initial Data Inventory Report",
        "",
        "Generated automatically by `scripts/01_inventory.py` from unmodified files in `data/original/`.",
        "",
        "## 1. High-Level Dataset Summary",
        "",
        "| Dataset | Filename | Format | Rows | Cols | Exact Dup Rows | Key Dup Rows | Admin Units | Years | Months |",
        "|---|---|---|---:|---:|---:|---:|---:|---|---|",
    ]

    details_sections = []

    for meta in INPUT_FILES:
        fpath = meta["path"]
        df = pd.read_csv(fpath, low_memory=False)
        n_rows, n_cols = df.shape
        exact_dups = int(df.duplicated().sum())
        key_dups = int(df.duplicated(subset=meta["key_cols"]).sum())
        admin_col = detect_admin_col(df)
        n_units = int(df[admin_col].nunique()) if admin_col else "N/A"
        years_str = (
            f"{int(df['year'].min())}–{int(df['year'].max())} ({df['year'].nunique()} yrs)"
            if "year" in df.columns
            else "Static"
        )
        months_str = (
            f"{int(df['month'].min())}–{int(df['month'].max())} ({df['month'].nunique()} mos)"
            if "month" in df.columns
            else "N/A"
        )

        rel_path = fpath.relative_to(PROJECT_DIR)
        lines.append(
            f"| {meta['name']} | `{rel_path}` | CSV | {n_rows:,} | {n_cols} | {exact_dups} | {key_dups} | {n_units} | {years_str} | {months_str} |"
        )

        # Detailed per-dataset section
        sec = [
            f"## 2.{len(details_sections) + 1} {meta['name']}",
            "",
            f"- **File:** `{rel_path}` ({fpath.stat().st_size / (1024*1024):.2f} MB)",
            f"- **Likely Source:** {meta['source']}",
            f"- **Spatial Resolution:** {meta['spatial_res']}",
            f"- **Temporal Resolution:** {meta['temporal_res']}",
            f"- **Row Grain:** {meta['grain']}",
            f"- **Dimensions:** {n_rows:,} rows × {n_cols} columns",
            f"- **Exact Duplicate Rows:** {exact_dups}",
            f"- **Primary Key Duplicate Rows ({', '.join(meta['key_cols'])}):** {key_dups}",
            "",
            "| # | Column | Dtype | Missing | Missing % | Unique | Min | Max |",
            "|---:|---|---|---:|---:|---:|---|---|",
        ]

        for idx, col in enumerate(df.columns, 1):
            s = df[col]
            miss = int(s.isna().sum())
            miss_pct = 100.0 * miss / n_rows if n_rows else 0.0
            uniq = int(s.nunique(dropna=True))
            if pd.api.types.is_numeric_dtype(s) and s.dtype != bool:
                s_valid = s.dropna()
                vmin = f"{s_valid.min():.4g}" if len(s_valid) else "NaN"
                vmax = f"{s_valid.max():.4g}" if len(s_valid) else "NaN"
            else:
                vmin = "-"
                vmax = "-"
            sec.append(
                f"| {idx} | `{col}` | `{s.dtype}` | {miss:,} | {miss_pct:.2f}% | {uniq:,} | {vmin} | {vmax} |"
            )

        sec.append("")
        details_sections.append("\n".join(sec))

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.extend(details_sections)

    out_path = REPORTS_DIR / "data_inventory.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
