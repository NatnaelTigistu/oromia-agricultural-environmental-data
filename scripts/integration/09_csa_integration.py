#!/usr/bin/env python3
"""
Phase 7 (Dataset D): Future CSA Integration Validation & Seasonal Aggregation Template.
Provides a reusable validation and join function for when Central Statistical Agency (CSA)
crop yield records become available. Does NOT fabricate CSA observations.
"""

from pathlib import Path
import argparse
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

# Illustrative Ethiopian Meher crop-season month windows (SUBJECT TO VERIFICATION with CSA/MoA)
DEFAULT_SEASON_WINDOWS = {
    "meher_main": [6, 7, 8, 9, 10],  # Jun-Oct (typical Oromia Kiremt/Meher growing window)
}

REQUIRED_CSA_COLS = [
    "adm3_pcode",       # or adm2_pcode if zone-level
    "production_year",  # e.g., 2020 (Ethiopian/Gregorian year clearly documented)
    "season",           # e.g., Meher or Belg
    "crop",             # Maize, Wheat, or Teff
    "yield_qt_ha",      # Target: quintals per hectare (or kg/ha, explicitly converted)
]


def validate_csa_dataframe(csa_df: pd.DataFrame) -> None:
    missing_cols = [c for c in REQUIRED_CSA_COLS if c not in csa_df.columns]
    if missing_cols:
        raise ValueError(f"CSA dataset missing required columns: {missing_cols}")

    if (csa_df["yield_qt_ha"] < 0).any():
        raise ValueError("Negative yield values found in CSA dataset.")

    env_codes = set(pd.read_csv(STATIC_DIR / "oromia_soil_topography_static.csv")["adm3_pcode"])
    csa_codes = set(csa_df["adm3_pcode"].astype(str).str.strip())
    unmatched = csa_codes - env_codes
    if unmatched:
        print(f"WARNING: {len(unmatched)} CSA adm3_pcode values not found in Oromia environmental dataset: {sorted(list(unmatched))[:10]}")


def main():
    parser = argparse.ArgumentParser(description="Validate and join CSA yield CSV with Oromia environmental data.")
    parser.add_argument("--csa-csv", type=str, default=None, help="Path to verified CSA yield CSV.")
    args = parser.parse_args()

    if args.csa_csv is None:
        print("No CSA CSV provided (--csa-csv). See data/future_csa_integration/csa_join_specification.md for schema.")
        return

    csa_df = pd.read_csv(args.csa_csv)
    validate_csa_dataframe(csa_df)
    print("CSA schema validation passed. Ready for crop-season aggregation and join.")


if __name__ == "__main__":
    main()
