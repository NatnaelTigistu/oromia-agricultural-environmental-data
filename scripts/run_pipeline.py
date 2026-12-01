#!/usr/bin/env python3
"""End-to-end runner for the Oromia environmental data preprocessing, validation, and integration pipeline."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.paths import PROJECT_DIR, get_logger

logger = get_logger("run_pipeline")

PIPELINE_STEPS = [
    ("01 Inventory", "scripts/preprocessing/01_inventory.py"),
    ("02 Profile Data", "scripts/preprocessing/02_profile_data.py"),
    ("04 Validate Geography", "scripts/validation/04_validate_geography.py"),
    ("05 Validate Temporal Coverage", "scripts/validation/05_validate_temporal_coverage.py"),
    ("03 Clean Sources", "scripts/preprocessing/03_clean_sources.py"),
    ("06 Engineer Features", "scripts/preprocessing/06_engineer_features.py"),
    ("07 Integrate Environmental Data", "scripts/integration/07_integrate_environmental_data.py"),
    ("08 Validate Outputs", "scripts/validation/08_validate_outputs.py"),
]


def main() -> None:
    """Execute each pipeline stage sequentially, failing fast on error."""
    for label, rel_script in PIPELINE_STEPS:
        script_path = PROJECT_DIR / rel_script
        if not script_path.is_file():
            raise FileNotFoundError(f"Pipeline script missing: {script_path}")
        logger.info("Running %s (%s)...", label, rel_script)
        result = subprocess.run([sys.executable, str(script_path)], cwd=str(PROJECT_DIR))
        if result.returncode != 0:
            raise RuntimeError(f"Step '{label}' failed with exit code {result.returncode}.")
    logger.info("All %d pipeline steps completed successfully.", len(PIPELINE_STEPS))


if __name__ == "__main__":
    main()
