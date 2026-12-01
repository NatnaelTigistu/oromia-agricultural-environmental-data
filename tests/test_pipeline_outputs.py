#!/usr/bin/env python3
"""Automated data quality, schema, geographic, temporal, and integrity tests for Oromia environmental datasets."""

from __future__ import annotations

import hashlib
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from scripts.paths import (  # noqa: E402
    META_DIR,
    MONTHLY_DIR,
    RAW_DIR,
    STATIC_DIR,
)


class TestRawChecksums(unittest.TestCase):
    """Verify that raw CSV files match their recorded SHA-256 checksums."""

    def test_raw_csv_checksums_unchanged(self) -> None:
        checksum_file = META_DIR / "checksums.sha256"
        self.assertTrue(checksum_file.is_file(), "Missing data/metadata/checksums.sha256")
        lines = [ln.strip() for ln in checksum_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
        self.assertGreaterEqual(len(lines), 20)
        for line in lines:
            expected_hash, rel_path = line.split(None, 1)
            target = RAW_DIR / rel_path.lstrip("./")
            self.assertTrue(target.is_file(), f"Missing raw file: {target}")
            actual_hash = hashlib.sha256(target.read_bytes()).hexdigest()
            self.assertEqual(actual_hash, expected_hash, f"Checksum mismatch for {rel_path}")


class TestProcessedDatasets(unittest.TestCase):
    """Validate schemas, keys, dates, geography, ranges, and join cardinality of processed outputs."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.monthly = pd.read_csv(MONTHLY_DIR / "oromia_environmental_monthly.csv")
        cls.static = pd.read_csv(STATIC_DIR / "oromia_soil_topography_static.csv")

    def test_row_counts_and_cardinality(self) -> None:
        self.assertEqual(self.monthly.shape, (41880, 137))
        self.assertEqual(self.static.shape, (349, 76))

    def test_unique_primary_keys(self) -> None:
        self.assertFalse(self.monthly.duplicated(["adm3_pcode", "year", "month"]).any())
        self.assertFalse(self.static.duplicated(["adm3_pcode"]).any())

    def test_geographic_consistency(self) -> None:
        self.assertEqual(set(self.monthly["adm1_name"]), {"Oromia"})
        self.assertEqual(set(self.monthly["adm1_pcode"]), {"ET04"})
        self.assertEqual(set(self.monthly["adm3_pcode"]), set(self.static["adm3_pcode"]))
        self.assertEqual(self.static["adm3_pcode"].nunique(), 349)

    def test_temporal_validity(self) -> None:
        self.assertTrue(self.monthly["year"].between(2015, 2024).all())
        self.assertTrue(self.monthly["month"].between(1, 12).all())
        counts_per_woreda = self.monthly.groupby("adm3_pcode").size()
        self.assertTrue((counts_per_woreda == 120).all())

    def test_missing_values_and_no_zero_fill(self) -> None:
        self.assertEqual(self.monthly["chirps_total_mm"].isna().sum(), 0)
        self.assertEqual(self.monthly["tc_tmean_c"].isna().sum(), 0)
        self.assertEqual(self.monthly["era5_t2m_mean_c"].isna().sum(), 0)
        # Landsat missingness must be preserved as NaN, not zero-filled
        self.assertEqual(int(self.monthly["landsat_ndvi_mean"].isna().sum()), 1527)

    def test_physical_ranges_and_units(self) -> None:
        self.assertTrue((self.monthly["chirps_total_mm"] >= 0).all())
        self.assertTrue(self.monthly["era5_rh_pct"].between(0, 100).all())
        ndvi = self.monthly["landsat_ndvi_mean"].dropna()
        self.assertTrue(ndvi.between(-1.0, 1.0).all())
        self.assertTrue(self.static["cropland_fraction"].between(0, 1).all())
        cn_med = float(self.static["cn_ratio_0_30cm"].median())
        self.assertTrue(8.0 <= cn_med <= 16.0, f"Unexpected median C:N ratio: {cn_med}")

    def test_missingness_status_consistency(self) -> None:
        ri_na = self.monthly["chirps_rain_intensity_mm_day"].isna()
        ri_status_na = self.monthly["chirps_rain_intensity_status"].isin(
            ["no_rainy_days", "trace_rainfall", "missing_source_data"]
        )
        self.assertTrue((ri_na == ri_status_na).all())

        ls_na = self.monthly["landsat_ndvi_mean"].isna()
        ls_status_na = self.monthly["landsat_obs_status"] == "cloud_masked_unavailable"
        self.assertTrue((ls_na == ls_status_na).all())


if __name__ == "__main__":
    unittest.main(verbosity=2)
