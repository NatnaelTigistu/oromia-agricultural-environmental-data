#!/usr/bin/env python3
"""
End-to-end pipeline to validate, merge, and document Oromia woreda-level
static topography, SoilGrids 250 m, and iSDAsoil 30 m datasets.

Reads from `inputs/` (copies of the 17 validated GEE export CSVs) so raw files
in the repository root are never modified, and writes final deliverables to `final/`.
"""

from __future__ import annotations

import glob
import os
import shutil
from pathlib import Path
import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent.parent
INPUT_DIR = ROOT_DIR / "data" / "raw" / "soil_topography" / "parts"
FINAL_DIR = ROOT_DIR / "data" / "raw" / "soil_topography"

DEPTHS = ["0_5cm", "5_15cm", "15_30cm", "30_60cm"]
SHARED_ID_COLS = [
    "adm3_pcode",
    "adm3_name",
    "adm2_name",
    "adm2_pcode",
    "adm1_name",
    "adm1_pcode",
    "area_km2",
    "script_version",
]


def load_partitions(pattern: str) -> pd.DataFrame:
    """Load and concatenate sorted CSV partition files."""
    files = sorted(glob.glob(str(INPUT_DIR / pattern)))
    if len(files) != 8:
        raise FileNotFoundError(f"Expected 8 files for {pattern}, found {len(files)}")
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True)


def verify_merge_keys(topo: pd.DataFrame, soil: pd.DataFrame, isda: pd.DataFrame) -> None:
    """Verify uniqueness and exact 1:1 key alignment across datasets."""
    for name, df in [("topo", topo), ("soil", soil), ("isda", isda)]:
        if df["adm3_pcode"].isna().any():
            raise ValueError(f"{name} contains null adm3_pcode")
        dups = df["adm3_pcode"].duplicated().sum()
        if dups:
            raise ValueError(f"{name} contains {dups} duplicate adm3_pcode rows")

    topo_keys = set(topo["adm3_pcode"])
    soil_keys = set(soil["adm3_pcode"])
    isda_keys = set(isda["adm3_pcode"])
    if topo_keys != soil_keys:
        raise ValueError("Mismatch between topo and soil adm3_pcode sets")
    if topo_keys != isda_keys:
        raise ValueError("Mismatch between topo and isda adm3_pcode sets")


def build_data_dictionary(merged_cols: list[str], isda_cols: list[str]) -> pd.DataFrame:
    """Construct the updated v3.0 data dictionary for all final columns."""
    rows = []

    id_meta = {
        "adm3_pcode": ("Boundary file (eth_admin3)", "text", "n/a", "none", "OCHA/HDX Admin 3 P-code (primary join key)", "Unique identifier for Oromia woredas"),
        "adm3_name": ("Boundary file (eth_admin3)", "text", "n/a", "none", "Admin 3 (woreda) name", "May not be unique across zones; always join on adm3_pcode"),
        "adm2_name": ("Boundary file (eth_admin3)", "text", "n/a", "none", "Admin 2 (zone) name", "Administrative parent zone"),
        "adm2_pcode": ("Boundary file (eth_admin3)", "text", "n/a", "none", "Admin 2 (zone) P-code", "Administrative parent zone code"),
        "adm1_name": ("Boundary file (eth_admin3)", "text", "n/a", "none", "Admin 1 (region) name", "Filtered to Oromia"),
        "adm1_pcode": ("Boundary file (eth_admin3)", "text", "n/a", "none", "Admin 1 (region) P-code", "ET04 for Oromia"),
        "area_km2": ("Boundary file (eth_admin3)", "km2", "n/a", "none", "Polygon area in km2", "Use with small_area_flag to identify small urban/town woredas (<15 km2) where 250 m soil pixels are coarse"),
        "low_crop_flag": ("Derived in build_final_dataset.py", "boolean", "n/a", "none", "True when cropland_fraction < 0.05 (26 woredas)", "Flag for unreliable cropland-weighted soil/topo averages; test model sensitivity with/without these rows"),
        "small_area_flag": ("Derived in build_final_dataset.py", "boolean", "n/a", "none", "True when area_km2 < 15 (11 urban/town woredas)", "Flag where 250 m SoilGrids pixels are coarse relative to woreda polygon; test model sensitivity with/without these rows"),
    }

    topo_meta = {
        "cropland_fraction": ("ESA WorldCover v200 (2021), 10 m, class 40", "fraction (0-1)", "n/a", "whole-woreda mean", "Share of woreda area classified as cropland (class 40) in 2021", "2021 static snapshot; does not distinguish crop types; very low values (<0.01) make cropland-weighted means unreliable"),
        "elevation_mean": ("Copernicus DEM GLO-30, 30 m", "m", "n/a", "whole-woreda mean", "Mean elevation over all pixels in woreda", "GLO-30 is a Digital Surface Model (DSM, includes canopy/buildings), not bare-earth DTM"),
        "elevation_stdDev": ("Copernicus DEM GLO-30, 30 m", "m", "n/a", "whole-woreda stdDev", "Computed as sqrt(mean(x^2) - mean^2) in GEE v3.0", "Differs by up to ~0.4 m from EE's built-in stdDev reducer due to edge-pixel weighting; DSM caveat applies"),
        "slope_mean": ("Copernicus DEM GLO-30, 30 m", "deg", "n/a", "whole-woreda mean", "Mean of ee.Terrain.slope over all pixels", "Derived from GLO-30 DSM"),
        "slope_stdDev": ("Copernicus DEM GLO-30, 30 m", "deg", "n/a", "whole-woreda stdDev", "Computed as sqrt(mean(x^2) - mean^2) of ee.Terrain.slope", "Differs slightly from EE's built-in stdDev reducer due to edge-pixel weighting"),
        "aspect_mean": ("Copernicus DEM GLO-30, 30 m", "deg (0-360, clockwise from N)", "n/a", "whole-woreda circular mean", "atan2(mean(sin), mean(cos)) of ee.Terrain.aspect; flat pixels excluded", "Weak predictor at woreda level because opposing slopes cancel out"),
        "northness_mean": ("Copernicus DEM GLO-30, 30 m", "unitless (-1 to 1)", "n/a", "whole-woreda mean", "Mean of cos(aspect) over non-flat pixels", "Captures north-south slope orientation"),
        "eastness_mean": ("Copernicus DEM GLO-30, 30 m", "unitless (-1 to 1)", "n/a", "whole-woreda mean", "Mean of sin(aspect) over non-flat pixels", "Captures east-west slope orientation"),
        "elevation_crop_mean": ("Copernicus DEM GLO-30 (30 m) + ESA WorldCover v200 (2021, class 40)", "m", "n/a", "cropland-fraction weighted", "Mean elevation weighted by per-pixel cropland fraction; empty if no cropland", "GLO-30 is a DSM; unreliable if cropland_fraction is very small"),
        "slope_crop_mean": ("Copernicus DEM GLO-30 (30 m) + ESA WorldCover v200 (2021, class 40)", "deg", "n/a", "cropland-fraction weighted", "Mean slope weighted by per-pixel cropland fraction; empty if no cropland", "Unreliable if cropland_fraction is very small"),
        "aspect_crop_mean": ("Copernicus DEM GLO-30 (30 m) + ESA WorldCover v200 (2021, class 40)", "deg (0-360, clockwise from N)", "n/a", "cropland-fraction weighted circular mean", "Circular mean from cropland-weighted sin/cos of aspect", "Opposing slopes cancel at woreda scale"),
        "northness_crop_mean": ("Copernicus DEM GLO-30 (30 m) + ESA WorldCover v200 (2021, class 40)", "unitless (-1 to 1)", "n/a", "cropland-fraction weighted", "Cropland-weighted mean of cos(aspect)", "Unreliable if cropland_fraction is very small"),
        "eastness_crop_mean": ("Copernicus DEM GLO-30 (30 m) + ESA WorldCover v200 (2021, class 40)", "unitless (-1 to 1)", "n/a", "cropland-fraction weighted", "Cropland-weighted mean of sin(aspect)", "Unreliable if cropland_fraction is very small"),
        "elev_lt1500_crop_share": ("Copernicus DEM GLO-30 (30 m) + ESA WorldCover v200 (2021, class 40)", "fraction (0-1)", "n/a", "cropland-fraction weighted", "Share of woreda cropland below 1500 m (kolla/lowland)", "Shares across the 3 elevation bands sum to 1"),
        "elev_1500_2300_crop_share": ("Copernicus DEM GLO-30 (30 m) + ESA WorldCover v200 (2021, class 40)", "fraction (0-1)", "n/a", "cropland-fraction weighted", "Share of woreda cropland between 1500 and 2300 m (woina dega/midland)", "Shares across the 3 elevation bands sum to 1"),
        "elev_gte2300_crop_share": ("Copernicus DEM GLO-30 (30 m) + ESA WorldCover v200 (2021, class 40)", "fraction (0-1)", "n/a", "cropland-fraction weighted", "Share of woreda cropland at or above 2300 m (dega/highland)", "Shares across the 3 elevation bands sum to 1"),
    }

    soil_props = {
        "soc": ("SoilGrids 250 m (projects/soilgrids-isric/soc_mean)", "g/kg", "Soil organic carbon; stored value / 10", "250 m pixels coarse for small urban woredas"),
        "phh2o": ("SoilGrids 250 m (projects/soilgrids-isric/phh2o_mean)", "pH (water)", "Soil pH in H2O; stored value / 10", "250 m pixels coarse for small urban woredas"),
        "clay": ("SoilGrids 250 m (projects/soilgrids-isric/clay_mean)", "% (g/100g)", "Clay content; stored value / 10", "clay + sand + silt sums to ~100%"),
        "sand": ("SoilGrids 250 m (projects/soilgrids-isric/sand_mean)", "% (g/100g)", "Sand content; stored value / 10", "clay + sand + silt sums to ~100%"),
        "silt": ("SoilGrids 250 m (projects/soilgrids-isric/silt_mean)", "% (g/100g)", "Silt content; stored value / 10", "clay + sand + silt sums to ~100%"),
        "nitrogen": ("SoilGrids 250 m (projects/soilgrids-isric/nitrogen_mean)", "g/kg (UNCORRECTED RAW EXPORT)", "Total nitrogen as exported by GEE script (labelled /100)", "WARNING: ~10x too high (C:N ~1.1-1.25); use nitrogen_*_gkg_corrected for modeling"),
        "cec": ("SoilGrids 250 m (projects/soilgrids-isric/cec_mean)", "cmol(c)/kg", "Cation exchange capacity (pH 7); stored value / 10", "250 m pixels coarse for small urban woredas"),
        "bdod": ("SoilGrids 250 m (projects/soilgrids-isric/bdod_mean)", "kg/dm3", "Bulk density of fine earth; stored value / 100", "250 m pixels coarse for small urban woredas"),
    }

    prov_meta = {
        "soil_valid_fraction": ("SoilGrids 250 m (projects/soilgrids-isric/soc_mean, 0-5 cm mask)", "fraction (0-1)", "n/a", "cropland-fraction weighted", "Share of cropland with valid SoilGrids data", "Assumes all 32 SoilGrids bands share the same valid-data mask as SOC 0-5 cm"),
        "topo_scale_m": ("GEE script v3.0", "m", "n/a", "metadata", "Nominal export scale for topography (30 m)", "Constant provenance column"),
        "soil_scale_m": ("GEE script v3.0", "m", "n/a", "metadata", "Nominal export scale for SoilGrids (250 m)", "Constant provenance column"),
        "script_version": ("GEE script v3.0", "text", "n/a", "metadata", "GEE extraction script version and date (v3.0 (2026-11-29))", "Constant provenance column"),
    }

    for col in merged_cols:
        if col in id_meta:
            src, unit, depth, wt, proc, cav = id_meta[col]
        elif col in topo_meta:
            src, unit, depth, wt, proc, cav = topo_meta[col]
        elif col in prov_meta:
            src, unit, depth, wt, proc, cav = prov_meta[col]
        elif col.endswith("_gkg_corrected"):
            depth = col.split("_")[1] + "-" + col.split("_")[2]
            src = "SoilGrids 250 m (projects/soilgrids-isric/nitrogen_mean) + pandas post-processing"
            unit = "g/kg"
            wt = "cropland-fraction weighted"
            proc = "Raw exported nitrogen_*_gkg divided by 10 (total divisor 1000 from raw asset)"
            cav = "The projects/soilgrids-isric/nitrogen_mean asset stores values about 10x higher than the catalog documentation states. The raw median at 1 km over Oromia is 2863 for 0-5 cm, which gives 2.86 g/kg when divided by 1000. This was confirmed on 2026-11-29. Keep using nitrogen_*_gkg_corrected; never use raw nitrogen_*_gkg."
        else:
            prop = col.split("_")[0]
            depth = col.split("_")[1] + "-" + col.split("_")[2]
            src, unit, proc, cav = soil_props[prop]
            wt = "cropland-fraction weighted"
            proc = f"{proc}; empty if no cropland"
        rows.append({
            "column": col,
            "dataset_file": "soil_topography_woreda_static.csv",
            "source": src,
            "unit": unit,
            "depth": depth,
            "weighting": wt,
            "processing": proc,
            "caveats": cav,
        })

    isda_meta = {
        "isda_p": ("iSDAsoil 30 m (ISDASOIL/Africa/v1/phosphorus_extractable)", "ppm (mg/kg)", "Extractable phosphorus; exp(stored/10) - 1"),
        "isda_k": ("iSDAsoil 30 m (ISDASOIL/Africa/v1/potassium_extractable)", "ppm (mg/kg)", "Extractable potassium; exp(stored/10) - 1"),
        "isda_zn": ("iSDAsoil 30 m (ISDASOIL/Africa/v1/zinc_extractable)", "ppm (mg/kg)", "Extractable zinc; exp(stored/10) - 1"),
        "isda_s": ("iSDAsoil 30 m (ISDASOIL/Africa/v1/sulphur_extractable)", "ppm (mg/kg)", "Extractable sulphur; exp(stored/10) - 1"),
    }
    for col in isda_cols:
        if col in id_meta or col == "script_version":
            continue
        if col == "isda_valid_fraction":
            rows.append({
                "column": col,
                "dataset_file": "isda_nutrients_woreda_static.csv",
                "source": "iSDAsoil 30 m (ISDASOIL/Africa/v1)",
                "unit": "fraction (0-1)",
                "depth": "n/a",
                "weighting": "cropland-fraction weighted",
                "processing": "Share of cropland with valid iSDA data (0-20 cm layer)",
                "caveats": "Min observed in Oromia is 0.9938",
            })
        elif col in ("isda_source", "isda_weighting"):
            rows.append({
                "column": col,
                "dataset_file": "isda_nutrients_woreda_static.csv",
                "source": "GEE script v2.0 (2026-11-28)",
                "unit": "text",
                "depth": "n/a",
                "weighting": "metadata",
                "processing": "Constant provenance column",
                "caveats": "Exported by v2.0 script",
            })
        else:
            prefix = "_".join(col.split("_")[:2])
            depth = col.split("_")[2] + "-" + col.split("_")[3]
            src, unit, proc = isda_meta[prefix]
            rows.append({
                "column": col,
                "dataset_file": "isda_nutrients_woreda_static.csv",
                "source": src,
                "unit": unit,
                "depth": depth,
                "weighting": "cropland-fraction weighted",
                "processing": f"{proc}; empty if no cropland",
                "caveats": "Kept separate from SoilGrids; also available in soil_topography_isda_woreda_static.csv",
            })

    return pd.DataFrame(rows)


def main() -> None:
    FINAL_DIR.mkdir(parents=True, exist_ok=True)

    topo = load_partitions("topo_woreda_part*of8.csv")
    soil = load_partitions("soil_woreda_part*of8.csv")
    isda = pd.read_csv(INPUT_DIR / "isda_nutrients_woreda_static.csv")

    verify_merge_keys(topo, soil, isda)

    # Merge topo and soil without duplicating shared ID/metadata columns
    soil_drop = [c for c in SHARED_ID_COLS if c != "adm3_pcode" and c in soil.columns]
    merged = topo.merge(soil.drop(columns=soil_drop), on="adm3_pcode", how="inner")

    # Add clearly labelled corrected nitrogen columns while keeping raw exported columns untouched
    for d in DEPTHS:
        raw_col = f"nitrogen_{d}_gkg"
        corr_col = f"nitrogen_{d}_gkg_corrected"
        merged[corr_col] = merged[raw_col] / 10.0

    # Add reliability flags instead of dropping rows
    merged["low_crop_flag"] = merged["cropland_fraction"] < 0.05
    merged["small_area_flag"] = merged["area_km2"] < 15.0

    # Reorder columns logically: IDs, topo, soil (with corrected N right after raw N), flags, provenance
    prov_cols = ["soil_valid_fraction", "low_crop_flag", "small_area_flag", "topo_scale_m", "soil_scale_m", "script_version"]
    other_cols = [c for c in merged.columns if c not in prov_cols]
    merged = merged[other_cols + prov_cols].sort_values("adm3_pcode").reset_index(drop=True)

    # Save primary merged dataset
    out_main = FINAL_DIR / "soil_topography_woreda_static.csv"
    merged.to_csv(out_main, index=False)

    # Copy separate iSDA file untouched
    out_isda = FINAL_DIR / "isda_nutrients_woreda_static.csv"
    shutil.copy2(INPUT_DIR / "isda_nutrients_woreda_static.csv", out_isda)

    # Optional combined SoilGrids + topo + iSDA file (never replacing SoilGrids columns)
    isda_drop = [c for c in ["adm3_name", "adm2_name", "adm2_pcode", "adm1_name", "adm1_pcode", "script_version"] if c in isda.columns]
    merged_all = merged.merge(isda.drop(columns=isda_drop), on="adm3_pcode", how="inner")
    out_all = FINAL_DIR / "soil_topography_isda_woreda_static.csv"
    merged_all.to_csv(out_all, index=False)

    # Build and save data dictionary
    dd = build_data_dictionary(list(merged.columns), list(isda.columns))
    out_dd = FINAL_DIR / "data_dictionary.csv"
    dd.to_csv(out_dd, index=False)

    print(f"Wrote {out_main} ({merged.shape[0]} rows, {merged.shape[1]} cols)")
    print(f"Wrote {out_isda} ({isda.shape[0]} rows, {isda.shape[1]} cols)")
    print(f"Wrote {out_all} ({merged_all.shape[0]} rows, {merged_all.shape[1]} cols)")
    print(f"Wrote {out_dd} ({dd.shape[0]} rows)")


if __name__ == "__main__":
    main()
