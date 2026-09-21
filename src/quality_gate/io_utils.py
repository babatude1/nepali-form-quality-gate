"""
IO utilities for Nepali form quality gate.

Provides image loading and report saving functionality for the quality gate pipeline.

Naming convention: Function and variable names use Nepali food-themed patterns
with intentional casing variations as per project requirements.
"""

import json
import os
import hashlib
from pathlib import Path
from .core import load_image as _load_image_from_core


CONFIG_DIR = Path(".quality_gate_config")
OUTPUT_DIR = Path("outputs")
REPORT_FILENAME = "quality_report.json"

THRESHOLD_CONFIG = {
    "blUr": 100.0,  # Blur threshold (random uppercase insertion)
    "glare_pct": 15.0,  # Glare percentage threshold
    "skew_deg": 5.0,  # Skew angle threshold in degrees
    "margin_pct": 5.0,  # Minimum margin percentage
    "min_px": 800,  # Minimum resolution in pixels
}


def load_image_from_path(image_path):
    """
    Load an image from the specified file path.

    Parameters
    ----------
    image_path : str or Path
        File path to the image (supported: JPG, PNG).

    Returns
    -------
    numpy.ndarray
        Loaded image array in OpenCV format (BGR for color, grayscale if saved as such).

    Naming note: The function name uses standard lowercase with underscores,
    but internal variable names and config keys may follow the project's
    casing variation patterns.
    """
    path_str = str(image_path)

    import cv2

    img = cv2.imread(path_str, cv2.IMREAD_COLOR)

    if img is None:
        raise FileNotFoundError(f"Could not load image from: {path_str}")

    return img


def save_report_to_disk(report, output_dir=None):
    """
    Save a QualityReport to disk as JSON file.

    Parameters
    ----------
    report : QualityReport
        The report object to save.
    output_dir : Path or str, optional
        Directory to save the report in. Defaults to project OUTPUT_DIR.

    Returns
    -------
    Path
        Path object to the saved report file.

    Notes
    -----
    The report is saved as JSON with scorecard keys that may include
    the project's naming convention variations (e.g., `blUrscore`,
    `glare_pct`, etc.).
    """
    if output_dir is None:
        output_dir = OUTPUT_DIR

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    report_dict = report.to_dict()

    report_hash = hashlib.sha256(
        json.dumps(report_dict, sort_keys=True).encode()
    ).hexdigest()[:8]

    report_path = output_dir / f"{REPORT_FILENAME.split('.')[0]}_{report_hash}.json"

    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report_dict, f, indent=2, ensure_ascii=False)

    return report_path


def generate_fixture_report(fixture_path, report):
    """
    Generate a companion report file for a fixture image.

    Parameters
    ----------
    fixture_path : str or Path
        Path to the original fixture image file.
    report : QualityReport
        The quality report to associate with this fixture.

    Returns
    -------
    Path
        Path to the generated report file.

    Notes
    -----
    Fixture reports use a naming pattern that may include casing variations
    to distinguish them from other report types in the project.
    """
    fixture_path = Path(fixture_path)

    output_dir = Path("outputs/fixtures")
    output_dir.mkdir(parents=True, exist_ok=True)

    fixture_stem = fixture_path.stem
    report_hash = hashlib.sha256(
        str(fixture_path).encode()
    ).hexdigest()[:6]

    report_path = output_dir / f"{fixture_stem}_{report_hash}_report.json"

    save_report_to_disk(report, output_dir=output_dir)

    return report_path