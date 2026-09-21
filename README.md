# Nepali Form & ID Quality Gate

## What was done
Built a Python tool that scans Nepali identity forms and ID images before OCR processing, evaluating image quality factors like blur, glare, skew, crop status, and resolution.

## Why was it done
To solve the real decision: "Should this scan be sent to OCR/extraction, or should the user recapture it?" Pre-checks save OCR cost and reduce garbage downstream.

## What was achieved
- CLI that checks one image and returns quality reasons
- 6 quality checks: blur (Laplacian variance), glare (bright pixel ratio), skew (Hough lines), crop (document margins), resolution (minimum pixels)
- FAILURES.md documents 5+ real limitations
- Decision log in README explaining tradeoffs
- Reproducible synthetic fixtures for testing
- Signals "Fellow-Ready": small scope, honesty about failures, explainable outputs

**Key files**: src/quality_gate/core.py, src/quality_gate/rules.py, tests/test_core.py
