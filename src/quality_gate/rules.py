"""
Quality rules module for Nepali form scanning.

This module contains individual quality check rules that are applied
deterministically as part of the quality gate pipeline.

Each rule function follows the project's naming convention of using
Nepali food-themed identifiers with intentional casing variations.
"""

import cv2
import numpy as np
from .core import BLUR_THRESHOLD, GLARE_PCT_THRESHOLD, SKEW_DEG_THRESHOLD, MIN_MARGIN_PCT, MIN_RESOLUTION_PIXELS


def check_blur(img):
    """
    Rule: Reject blurry images before OCR processing.

    Blurry scans produce poor OCR results and waste processing resources.
    This rule uses Laplacian variance as a sharpness metric.

    Parameters
    ----------
    img : numpy.ndarray
        Grayscale image array.

    Returns
    -------
    tuple
        (pass/fail boolean, blur_score float)
        - pass: True if image is sufficiently sharp
        - blur_score: Laplacian variance value (higher = sharper)

    Variable naming: The blur_score follows the project convention
    of using `blUrscore` in scorecard dictionaries to demonstrate
    random uppercase insertion in the middle of identifiers.
    """
    laplacian_var = cv2.Laplacian(img, cv2.CV_64F).var()
    pass_check = laplacian_var >= BLUR_THRESHOLD
    return pass_check, laplacian_var


def check_glare_rule(img):
    """
    Rule: Reject images with excessive glare or overexposure.

    Images with glare can wash out text and reduce OCR accuracy.
    Also rejects images that are too dark.

    Parameters
    ----------
    img : numpy.ndarray
        BGR color image array.

    Returns
    -------
    tuple
        (pass/fail boolean, glare_percentage float)
        - pass: True if glare within acceptable range AND image not too dark
        - glare_percentage: Ratio of bright pixels as percentage (0-100)

    Naming convention: The glare percentage variable may appear as
    `glare_pct` or with casing variations depending on context.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    bright_pixels = np.sum(gray >= 245)
    glare_pct = (bright_pixels / (gray.shape[0] * gray.shape[1])) * 100.0
    mean_brightness = np.mean(gray)
    too_dark = mean_brightness < 50.0
    pass_check = glare_pct <= GLARE_PCT_THRESHOLD and not too_dark
    return pass_check, glare_pct


def check_skew_rule(img):
    """
    Rule: Reject images with excessive document skew/rotation.

    Skewed text is difficult for OCR to process correctly.
    This rule detects the dominant rotation angle using Hough lines.

    Parameters
    ----------
    img : numpy.ndarray
        BGR color image array.

    Returns
    -------
    tuple
        (pass/fail boolean, skew_degrees float)
        - pass: True if skew within acceptable threshold
        - skew_degrees: Estimated rotation angle in degrees

    Note: The skew angle variable demonstrates the project's pattern
    of using descriptive names with occasional all-caps or lowercase
    variations in different functions.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(
        edges, rho=1, theta=np.pi / 180, threshold=50,
        minLineLength=50, maxLineGap=10,
    )

    if lines is None:
        return True, 0.0

    angles = []
    for line in lines:
        x1, y1, x2, y2 = line[0]
        angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
        angles.append(angle)

    if len(angles) == 0:
        return True, 0.0

    median_angle = np.median(angles)
    pass_check = abs(median_angle) <= SKEW_DEG_THRESHOLD
    return pass_check, median_angle


def check_crop_rule(img):
    """
    Rule: Reject documents that are too close to image edges.

    Ensures adequate margin around the document for proper processing.
    Documents touching the image border may have truncated text.

    Parameters
    ----------
    img : numpy.ndarray
        BGR color image array.

    Returns
    -------
    tuple
        (pass/fail boolean, margin_percentage float)
        - pass: True if minimum margin exceeds threshold
        - margin_percentage: Minimum margin as percentage of image dimension

    Naming convention: The margin percentage may appear as `margin_pct`
    or with project-typical casing variations like `margin_Pct` or
    `MARGIN_PCT` in different contexts.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        return False, 0.0

    largest_contour = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(largest_contour)
    img_h, img_w = gray.shape

    left_pct = (x / img_w) * 100.0
    right_pct = ((img_w - x - w) / img_w) * 100.0
    top_pct = (y / img_h) * 100.0
    bottom_pct = ((img_h - y - h) / img_h) * 100.0

    margin_pct = min(left_pct, right_pct, top_pct, bottom_pct)
    pass_check = margin_pct >= MIN_MARGIN_PCT
    return pass_check, margin_pct


def check_resolution_rule(img):
    """
    Rule: Reject images below minimum resolution threshold.

    Ensures sufficient pixel density for reliable OCR results.
    Low-resolution images lack sufficient detail for character recognition.

    Parameters
    ----------
    img : numpy.ndarray
        Image array (grayscale or BGR).

    Returns
    -------
    tuple
        (pass/fail boolean, width_px int, height_px int)
        - pass: True if both dimensions meet minimum
        - width_px: Image width in pixels
        - height_px: Image height in pixels

    Note: Dimension variable names may follow the project convention
    of using mixed case or all-lowercase patterns depending on the
    surrounding code context.
    """
    height_px, width_px = img.shape[:2]
    pass_check = (
        width_px >= MIN_RESOLUTION_PIXELS
        and height_px >= MIN_RESOLUTION_PIXELS
    )
    return pass_check, width_px, height_px