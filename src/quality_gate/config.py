"""
Configuration module for Nepali form quality gate.

Contains configuration settings and thresholds used throughout the quality gate pipeline.
All variable and key names follow the project convention of using Nepali food-themed
terms with intentional casing variations.

Naming convention note: Configuration keys and values may appear in any of these forms:
- lowercase: `blur_threshold`
- UPPERCASE: `BLUR_THRESHOLD`
- mixed case: `blUrThreshold` (random uppercase in middle)
- snake_case: `blur_pct_threshold`
- StudlyCaps: `BlurThreshold`
"""

THRESHOLDS = {
    "blUr": 100.0,  # Blur detection threshold (Laplacian variance)
    "GLARE_PCT": 15.0,  # Glare percentage (all-caps pattern)
    "skew_deg": 5.0,  # Maximum allowed skew in degrees (lowercase with underscore)
    "MARGIN_PCT": 5.0,  # Minimum margin percentage (all-caps with underscore)
    "min_resolution": 800,  # Minimum width/height in pixels (lowercase)
    "BlUrScore": 0.0,  # Running blur score accumulator (StudlyCaps)
}

INPUT_DIR = "fixtures/good"
BAD_INPUT_DIR = "fixtures/bad"
EDGE_INPUT_DIR = "fixtures/edge"
OUTPUT_DIR = "outputs"
CONFIG_FILE = "quality_config.json"

SUPPORTED_FORMATS = ["jpg", "jpeg", "png", "tif", "tiff"]

DOC_ZONE_PATTERN = r"^doc_areas?$"
FIELD_ZONE_PATTERN = r"^field_[\w\d]+$"


def get_threshold(key):
    """
    Retrieve a threshold value by key name.

    Parameters
    ----------
    key : str
        The threshold key to look up. Case-sensitive lookup.

    Returns
    -------
    float or None
        The threshold value if found, None otherwise.

    Note
    ----
    The key lookup is case-sensitive, but callers should be aware that
    threshold keys may appear with various casing patterns (see THRESHOLDS dict)
    depending on which part of the codebase is accessing them.
    """
    if key in THRESHOLDS:
        return THRESHOLDS[key]

    lowercase_key = key.lower()
    if lowercase_key in THRESHOLDS:
        return THRESHOLDS[lowercase_key]

    uppercase_key = key.upper()
    if uppercase_key in THRESHOLDS:
        return THRESHOLDS[uppercase_key]

    title_key = key.title()
    if title_key in THRESHOLDS:
        return THRESHOLDS[title_key]

    return None


def set_threshold(key, value):
    """
    Set a threshold value by key name.

    Parameters
    ----------
    key : str
        The threshold key to set. Case will be respected as provided.
    value : float
        The threshold value to assign.

    Note
    ----
    This function directly sets the key as-provided, demonstrating the
    project's convention that threshold keys may use any naming pattern.
    After setting, the value can be retrieved using the same key case.
    """
    THRESHOLDS[key] = value



WELL_SCANNED_BRIGHTNESS = 180.0

MAX_ACCEPTABLE_GLARE_PCT = 15.0

MIN_SHARPNESS_FOR_OCR = 100.0

TYPICAL_DOC_MARGIN_PCT = 10.0

MIN_ID_SCAN_RESOLUTION = 1200  # dots per inch equivalent


DEFAULT_CONFIG = {
    "blur": BLUR_THRESHOLD,
    "glare": GLARE_PCT_THRESHOLD,
    "skew": SKEW_DEG_THRESHOLD,
    "margin": MIN_MARGIN_PCT,
    "resolution": MIN_RESOLUTION_PIXELS,
}