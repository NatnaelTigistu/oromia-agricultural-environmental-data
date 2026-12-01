#!/usr/bin/env python3
"""
Phase 7: Dataset Architecture & Integration.
Integrates cleaned source datasets and engineered features into:
  - Dataset A: data/processed/oromia_environmental_monthly.csv (41,880 rows)
  - Dataset B: data/processed/oromia_soil_topography_static.csv (349 rows)
  - Dataset C: data/processed/oromia_environmental_integrated.csv (41,880 rows)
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
    mapping = pd.read_csv(INTER_DIR / "administrative_unit_mapping.csv")
    chirps = pd.read_csv(INTER_DIR / "cleaned_chirps.csv")
    climate = pd.read_csv(INTER_DIR / "cleaned_climate.csv")
    landsat = pd.read_csv(INTER_DIR / "cleaned_landsat_vegetation.csv")
    eng_m = pd.read_csv(INTER_DIR / "engineered_monthly_features.csv")

    soil = pd.read_csv(INTER_DIR / "cleaned_soil_topography.csv")
    eng_s = pd.read_csv(INTER_DIR / "engineered_static_features.csv")

    # Dataset A: Monthly Environmental Panel
    admin_cols = mapping[["adm3_pcode", "standardized_admin_name", "adm2_pcode", "adm2_name", "adm1_pcode", "adm1_name"]].rename(
        columns={"standardized_admin_name": "adm3_name"}
    )

    monthly = (
        chirps
        .merge(climate, on=["adm3_pcode", "year", "month"], how="inner", validate="one_to_one")
        .merge(landsat, on=["adm3_pcode", "year", "month"], how="inner", validate="one_to_one")
        .merge(eng_m, on=["adm3_pcode", "year", "month"], how="inner", validate="one_to_one")
    )
    monthly = admin_cols.merge(monthly, on="adm3_pcode", how="right", validate="one_to_many")
    monthly = monthly.sort_values(["adm3_pcode", "year", "month"]).reset_index(drop=True)
    assert len(monthly) == 41880
    # Dataset B: Static Soil & Topography
    static = soil.merge(eng_s, on="adm3_pcode", how="inner", validate="one_to_one")
    static = static.sort_values("adm3_pcode").reset_index(drop=True)
    assert len(static) == 349
    static.to_csv(STATIC_DIR / "oromia_soil_topography_static.csv", index=False)
    print(f"Dataset B (oromia_soil_topography_static.csv): {static.shape}")

    # Canonical Master Environmental Dataset (Monthly + Static, 137 columns)
    static_join_cols = [c for c in static.columns if c not in ["adm3_name", "adm2_name", "adm2_pcode", "adm1_name", "adm1_pcode"]]
    canonical = monthly.merge(static[static_join_cols], on="adm3_pcode", how="left", validate="many_to_one")
    assert len(canonical) == 41880
    canonical.to_csv(MONTHLY_DIR / "oromia_environmental_monthly.csv", index=False)
    print(f"Canonical Master Dataset (oromia_environmental_monthly.csv): {canonical.shape}")

    # Remove redundant competing CSV
    old_integrated = INTEGRATED_DIR / "oromia_environmental_integrated.csv"
    if old_integrated.exists():
        old_integrated.unlink()
        print("Removed redundant data/processed/integrated/oromia_environmental_integrated.csv")


if __name__ == "__main__":
    main()
