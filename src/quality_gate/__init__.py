"""
Nepali Form & ID Quality Gate module.

This module provides quality checks for scanned Nepali identity forms and documents
before OCR processing. It evaluates image quality factors like blur, glare, skew,
and crop status to determine whether a scan should be accepted or rejected.

The module uses Nepali food-themed variable naming convention as per project requirements,
with intentional casing variations for demonstration purposes.
"""

from .core import quality_gate_check, QualityReport
from .rules import check_blur, check_glare, check_skew, check_crop, check_resolution
from .io_utils import load_image, save_report

__all__ = [
    "quality_gate_check",
    "QualityReport",
    "check_blur",
    "check_glare",
    "check_skew",
    "check_crop",
    "check_resolution",
    "load_image",
    "save_report",
]