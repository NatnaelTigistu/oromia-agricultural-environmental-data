#!/usr/bin/env python3
"""
Phase 4 & 5: Source-Specific Independent Cleaning.
Reads unmodified files from data/original/ and canonical mapping from
data/intermediate/administrative_unit_mapping.csv, cleans each source independently,
and writes:
  - data/intermediate/cleaned_chirps.csv
  - data/intermediate/cleaned_climate.csv
  - data/intermediate/cleaned_landsat_vegetation.csv
  - data/intermediate/cleaned_soil_topography.csv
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


def clean_chirps(valid_codes: set) -> pd.DataFrame:
    df = pd.read_csv(require_file(RAW_CHIRPS))
    df["adm3_pcode"] = df["adm3_pcode"].astype(str).str.strip()
    assert set(df["adm3_pcode"]) == valid_codes
    assert not df.duplicated(["adm3_pcode", "year", "month"]).any()

    rename_map = {
        "total_mm": "chirps_total_mm",
        "mean_mm_day": "chirps_mean_mm_day",
        "rainy_days": "chirps_rainy_days",
        "max_daily_mm": "chirps_max_daily_mm",
        "sd_daily_mm": "chirps_sd_daily_mm",
        "max5day_mm": "chirps_max5day_mm",
        "max_dry_spell_days": "chirps_max_dry_spell_days",
    }
    drop_cols = ["adm3_name", "adm2_name", "adm2_pcode", "adm1_name", "adm1_pcode",
                 "rain_thresh_mm", "window_days", "chirps_scale_m", "script_version"]
    df = df.drop(columns=drop_cols).rename(columns=rename_map)
    df = df.sort_values(["adm3_pcode", "year", "month"]).reset_index(drop=True)
    df.to_csv(INTER_DIR / "cleaned_chirps.csv", index=False)
    print(f"cleaned_chirps.csv: {df.shape}")
    return df


def clean_climate(valid_codes: set) -> pd.DataFrame:
    tc = pd.read_csv(require_file(RAW_TERRACLIMATE))
    era5 = pd.read_csv(require_file(RAW_ERA5LAND))

    for d in (tc, era5):
        d["adm3_pcode"] = d["admin_code"].astype(str).str.strip()
        assert set(d["adm3_pcode"]) == valid_codes

    tc_drop = ["admin_code", "admin_name", "zone_name", "region_name", "centroid_fallback"]
    era5_drop = ["admin_code", "admin_name", "zone_name", "region_name", "centroid_fallback"]

    tc_clean = tc.drop(columns=tc_drop)
    era5_clean = era5.drop(columns=era5_drop)

    # Add explicit QC flags for known ERA5-Land anomalies without deleting data
    era5_clean["era5_pev_extreme_flag"] = era5_clean["era5_pev_mm"] > 400.0
    era5_clean["era5_precip_extreme_flag"] = era5_clean["era5_precip_mm"] > 800.0

    climate = tc_clean.merge(era5_clean, on=["adm3_pcode", "year", "month"], how="inner", validate="one_to_one")
    assert len(climate) == 41880
    climate = climate.sort_values(["adm3_pcode", "year", "month"]).reset_index(drop=True)
    climate.to_csv(INTER_DIR / "cleaned_climate.csv", index=False)
    print(f"cleaned_climate.csv: {climate.shape}")
    return climate


def clean_landsat(valid_codes: set) -> pd.DataFrame:
    df = pd.read_csv(require_file(RAW_LANDSAT))
    df["adm3_pcode"] = df["adm3_pcode"].astype(str).str.strip()
    assert set(df["adm3_pcode"]) == valid_codes
    assert not df.duplicated(["adm3_pcode", "year", "month"]).any()

    # Ensure -9999 is NaN if any remained
    df = df.replace([-9999, -9999.0], np.nan)

    rename_map = {
        "n_images_total": "landsat_n_images_total",
        "n_images_l9": "landsat_n_images_l9",
        "ndvi_mean": "landsat_ndvi_mean",
        "ndvi_median": "landsat_ndvi_median",
        "ndvi_max_mean": "landsat_ndvi_max_mean",
        "evi_mean": "landsat_evi_mean",
        "evi_median": "landsat_evi_median",
        "ndmi_mean": "landsat_ndmi_mean",
        "valid_pixel_fraction": "landsat_valid_pixel_fraction",
        "mean_valid_obs_per_pixel": "landsat_mean_valid_obs_per_pixel",
    }
    drop_cols = ["adm3_name", "adm2_name", "adm2_pcode", "adm1_name", "adm1_pcode",
                 "area_km2", "scale_m", "crop_only", "script_version"]
    df = df.drop(columns=drop_cols).rename(columns=rename_map)

    # Observation quality flags
    df["landsat_valid_flag"] = df["landsat_valid_pixel_fraction"] > 0.0
    df["landsat_low_coverage_flag"] = df["landsat_valid_pixel_fraction"] < 0.25

    df = df.sort_values(["adm3_pcode", "year", "month"]).reset_index(drop=True)
    df.to_csv(INTER_DIR / "cleaned_landsat_vegetation.csv", index=False)
    print(f"cleaned_landsat_vegetation.csv: {df.shape}")
    return df


def clean_soil_topography(valid_codes: set) -> pd.DataFrame:
    df = pd.read_csv(require_file(RAW_SOIL_TOPO))
    df["adm3_pcode"] = df["adm3_pcode"].astype(str).str.strip()
    assert set(df["adm3_pcode"]) == valid_codes
    assert not df.duplicated(["adm3_pcode"]).any()

    # Exclude confirmed erroneous raw nitrogen columns (10x scale error) and constant metadata
    erroneous_cols = [
        "nitrogen_0_5cm_gkg",
        "nitrogen_5_15cm_gkg",
        "nitrogen_15_30cm_gkg",
        "nitrogen_30_60cm_gkg",
    ]
    const_meta_cols = ["topo_scale_m", "soil_scale_m", "script_version", "isda_source", "isda_weighting"]
    df = df.drop(columns=erroneous_cols + const_meta_cols)

    # Rename corrected nitrogen columns cleanly while preserving provenance in docs
    df = df.rename(columns={
        "nitrogen_0_5cm_gkg_corrected": "nitrogen_0_5cm_gkg",
        "nitrogen_5_15cm_gkg_corrected": "nitrogen_5_15cm_gkg",
        "nitrogen_15_30cm_gkg_corrected": "nitrogen_15_30cm_gkg",
        "nitrogen_30_60cm_gkg_corrected": "nitrogen_30_60cm_gkg",
    })

    df = df.sort_values("adm3_pcode").reset_index(drop=True)
    df.to_csv(INTER_DIR / "cleaned_soil_topography.csv", index=False)
    print(f"cleaned_soil_topography.csv: {df.shape}")
    return df


def main():
    mapping = pd.read_csv(INTER_DIR / "administrative_unit_mapping.csv")
    valid_codes = set(mapping["adm3_pcode"].astype(str).str.strip())
    clean_chirps(valid_codes)
    clean_climate(valid_codes)
    clean_landsat(valid_codes)
    clean_soil_topography(valid_codes)


if __name__ == "__main__":
    main()
