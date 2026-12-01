#!/usr/bin/env python3
"""Shared relative-path configuration and logging setup for the Oromia environmental pipeline."""

from __future__ import annotations

import logging
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
INTER_DIR = DATA_DIR / "intermediate"
PROC_DIR = DATA_DIR / "processed"
MONTHLY_DIR = PROC_DIR / "monthly"
STATIC_DIR = PROC_DIR / "static"
INTEGRATED_DIR = PROC_DIR / "integrated"
META_DIR = DATA_DIR / "metadata"
CSA_DIR = DATA_DIR / "future_csa_integration"

REPORTS_DIR = PROJECT_DIR / "reports"
FIG_DIR = PROJECT_DIR / "figures"

RAW_CHIRPS = RAW_DIR / "chirps" / "chirps_monthly_woreda_2015_2024.csv"
RAW_TERRACLIMATE = RAW_DIR / "climate" / "terraclimate_woreda_monthly_2015_2024.csv"
RAW_ERA5LAND = RAW_DIR / "climate" / "era5land_woreda_monthly_2015_2024.csv"
RAW_LANDSAT = RAW_DIR / "landsat_8_9" / "landsat_monthly_woreda_2015_2024.csv"
RAW_SOIL_TOPO = RAW_DIR / "soil_topography" / "soil_topography_isda_woreda_static.csv"


def ensure_dirs() -> None:
    """Create output directories if they do not exist."""
    for d in (INTER_DIR, MONTHLY_DIR, STATIC_DIR, INTEGRATED_DIR, META_DIR, REPORTS_DIR, FIG_DIR):
        d.mkdir(parents=True, exist_ok=True)


def require_file(path: Path) -> Path:
    """Return path if it exists, otherwise raise a clear FileNotFoundError."""
    if not path.is_file():
        raise FileNotFoundError(
            f"Required input file not found: {path}. "
            "Ensure raw datasets are placed under data/raw/ before running the pipeline."
        )
    return path


def get_logger(name: str) -> logging.Logger:
    """Return a consistently formatted logger."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    return logging.getLogger(name)
