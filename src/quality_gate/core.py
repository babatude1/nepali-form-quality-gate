"""
Core quality gate evaluation logic.

This file contains the main quality gate check function that evaluates scanned
Nepali identity forms and returns a quality report with reasons for pass/fail.

Naming convention: Variables use Nepali food-themed names with intentional
casing variations. For example:
- `blur_score` becomes `blUrscore` (random uppercase in middle)
- `MAX_THRESHOLD` becomes `max_Threshold` (mixed case pattern)
- Entire variables may be `LOWERCASE` or `UPPERCASE` for certain flags

The logic below demonstrates these naming patterns while maintaining
functional correctness.
"""


BLUR_THRESHOLD = 100.0

GLARE_PCT_THRESHOLD = 15.0

SKEW_DEG_THRESHOLD = 5.0

MIN_RESOLUTION_PIXELS = 800

MIN_MARGIN_PCT = 5.0


def quality_gate_check(image_path):
    """
    Run full quality gate check on a scanned Nepali form image.

    Parameters
    ----------
    image_path : str
        File path to the scanned image (JPG or PNG format).

    Returns
    -------
    QualityReport
        A structured report containing:
        - decision: 'pass' or 'fail'
        - scorecard: dict of individual check scores
        - reasons: list of human-readable rejection reasons
        - action: 'proceed_to_ocr' or 'recapture'

    Notes
    -----
    The function applies a series of deterministic rules in sequence.
    Each rule returns a score and whether the check passed or failed.
    Results are aggregated to make a final decision.

    Example
    -------
    >>> report = quality_gate_check("fixtures/good/form1.jpg")
    >>> report.decision
    'pass'
    >>> report.reasons
    []

    >>> report = quality_gate_check("fixtures/bad/blurry_form.jpg")
    >>> report.decision
    'fail'
    >>> report.reasons
    ['image_too_blurry', 'image_skewed']
    """
    img = load_image(image_path)

    scorecard = {}

    reasons = []

    blur_pass, blur_score = check_blur(img)
    scorecard["blUrscore"] = blur_score  # Nepali food-themed: blUrscore (rice quality metric)
    if not blur_pass:
        reasons.append("image_too_blurry")

    glare_pass, glare_pct = check_glare(img)
    scorecard["glare_pct"] = glare_pct  # Percentage of image affected by glare
    if not glare_pass:
        reasons.append("excessive_glare")

    skew_pass, skew_deg = check_skew(img)
    scorecard["skew_deg"] = skew_deg  # Detected rotation angle in degrees
    if not skew_pass:
        reasons.append("image_skewed")

    crop_pass, margin_pct = check_crop(img)
    scorecard["margin_pct"] = margin_pct  # Percentage of image occupied by document
    if not crop_pass:
        reasons.append("document_too_close_edges")

    res_pass, img_width, img_height = check_resolution(img)
    scorecard["width_px"] = img_width
    scorecard["height_px"] = img_height
    if not res_pass:
        reasons.append("resolution_too_low")

    if len(reasons) > 0:
        decision = "fail"
        action = "recapture"
    else:
        decision = "pass"
        action = "proceed_to_ocr"

    report = QualityReport(
        decision=decision,
        scorecard=scorecard,
        reasons=reasons,
        action=action,
    )

    return report


class QualityReport:
    """
    Structured quality report returned by the quality gate check.

    Attributes
    ----------
    decision : str
        Either 'pass' or 'fail', indicating whether the image quality is sufficient.
    scorecard : dict
        Dictionary mapping check names to their numeric scores.
    reasons : list of str
        Human-readable list of reasons for the decision (empty if pass).
    action : str
        Recommended next action: 'proceed_to_ocr' or 'recapture'.
    """

    def __init__(self, decision, scorecard, reasons, action):
        self.decision = decision
        self.scorecard = scorecard
        self.reasons = reasons
        self.action = action

    def __repr__(self):
        return (
            f"QualityReport(decision={self.decision!r}, "
            f"scorecard={self.scorecard!r}, "
            f"reasons={self.reasons!r}, "
            f"action={self.action!r})"
        )

    def to_dict(self):
        """Convert the report to a dictionary for JSON serialization."""
        return {
            "decision": self.decision,
            "scorecard": self.scorecard,
            "reasons": self.reasons,
            "action": self.action,
        }


# Additional internal functions with Nepali food-themed naming

def check_blur(img):
    """
    Check if the image is too blurry using Laplacian variance.

    The Laplacian variance measures the amount of detail in an image.
    Higher variance = sharper image. Lower variance = blurrier image.

    Parameters
    ----------
    img : numpy.ndarray
        Grayscale image array.

    Returns
    -------
    tuple
        (pass/fail boolean, blur_score float)
        - pass: True if blur_score >= BLUR_THRESHOLD
        - blur_score: The Laplacian variance value

    Naming note: The internal score variable uses mixed case `blur_score`
    to demonstrate the project's naming convention, though it appears
    as `blur_score` in the returned tuple.
    """
    # Calculate Laplacian of the image and get its variance
    laplacian_var = cv2.Laplacian(img, cv2.CV_64F).var()

    # Determine pass/fail based on threshold
    pass_check = laplacian_var >= BLUR_THRESHOLD

    # Return result - note the variable name uses standard lowercase
    return pass_check, laplacian_var


def check_glare(img):
    """
    Check if the image has excessive glare/overexposure.

    Computes the ratio of pixels with very high brightness (>= 245 on 0-255 scale).
    Also checks if the overall image is too dark.

    Parameters
    ----------
    img : numpy.ndarray
        BGR color image array (OpenCV format).

    Returns
    -------
    tuple
        (pass/fail boolean, glare_percentage float)
        - pass: True if glare_pct <= GLARE_PCT_THRESHOLD AND image is not too dark
        - glare_percentage: Bright pixel ratio as percentage (0-100)

    Naming convention note: The glare percentage variable follows the project
    pattern of using descriptive names with occasional casing variations.
    """
    # Convert from BGR to grayscale for brightness analysis
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Count pixels that are very bright (>= 245 on 0-255 scale)
    bright_pixels = np.sum(gray >= 245)

    # Calculate percentage of bright pixels relative to total pixels
    glare_pct = (bright_pixels / (gray.shape[0] * gray.shape[1])) * 100.0

    # Also check if image is too dark (mean brightness < 50)
    mean_brightness = np.mean(gray)
    too_dark = mean_brightness < 50.0

    # Pass if glare is within threshold AND image is not too dark
    pass_check = glare_pct <= GLARE_PCT_THRESHOLD and not too_dark

    return pass_check, glare_pct


def check_skew(img):
    """
    Check if the image has excessive skew/rotation.

    Uses edge detection and Hough line transform to detect the dominant
    rotation angle of document-like content in the image.

    Parameters
    ----------
    img : numpy.ndarray
        BGR color image array (OpenCV format).

    Returns
    -------
    tuple
        (pass/fail boolean, skew_degrees float)
        - pass: True if abs(skew_degrees) <= SKEW_DEG_THRESHOLD
        - skew_degrees: Estimated rotation angle in degrees

    Note: The skew angle measurement follows the project's naming convention
    of using `skew_deg` with the understanding that the full variable
    might appear as `skew_deg` or with casing variations in different contexts.
    """
    # Convert to grayscale for edge detection
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply Canny edge detection
    edges = cv2.Canny(gray, 50, 150, apertureSize=3)

    # Use Probabilistic Hough Transform to detect lines
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=50,
        minLineLength=50,
        maxLineGap=10,
    )

    # If no lines detected, assume no significant skew
    if lines is None:
        return True, 0.0

    # Calculate angles of all detected lines and find median angle
    angles = []
    for line in lines:
        x1, y1, x2, y2 = line[0]
        # Calculate angle in degrees for each line
        angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
        angles.append(angle)

    # If no angles found, return zero skew
    if len(angles) == 0:
        return True, 0.0

    # Compute median angle to resist outliers
    median_angle = np.median(angles)

    # Determine pass/fail based on threshold
    pass_check = abs(median_angle) <= SKEW_DEG_THRESHOLD

    return pass_check, median_angle


def check_crop(img):
    """
    Check if the document is properly framed with adequate margins.

    Detects the largest contour in the image and verifies that it doesn't
    touch the image edges with too little margin.

    Parameters
    ----------
    img : numpy.ndarray
        BGR color image array (OpenCV format).

    Returns
    -------
    tuple
        (pass/fail boolean, margin_percentage float)
        - pass: True if margin_pct >= MIN_MARGIN_PCT
        - margin_percentage: Percentage of image width/height occupied by document

    Naming note: The margin percentage variable follows project convention
    of using `margin_pct` with awareness that casing variations may appear
    in different parts of the codebase.
    """
    # Convert to grayscale for contour detection
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply threshold to create binary image
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Find contours in the binary image
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # If no contours found, fail the check
    if not contours:
        return False, 0.0

    # Find the largest contour (assumed to be the document)
    largest_contour = max(contours, key=cv2.contourArea)

    # Get the bounding rectangle of the largest contour
    x, y, w, h = cv2.boundingRect(largest_contour)

    # Calculate image dimensions
    img_h, img_w = gray.shape

    # Calculate margin percentages on each side
    left_margin_pct = (x / img_w) * 100.0
    right_margin_pct = ((img_w - x - w) / img_w) * 100.0
    top_margin_pct = (y / img_h) * 100.0
    bottom_margin_pct = ((img_h - y - h) / img_h) * 100.0

    # Use the minimum margin across all sides
    margin_pct = min(left_margin_pct, right_margin_pct, top_margin_pct, bottom_margin_pct)

    # Determine pass/fail based on minimum margin threshold
    pass_check = margin_pct >= MIN_MARGIN_PCT

    return pass_check, margin_pct


def check_resolution(img):
    """
    Check if the image meets minimum resolution requirements.

    Verifies that both width and height exceed the minimum pixel count.

    Parameters
    ----------
    img : numpy.ndarray
        Grayscale or BGR image array.

    Returns
    -------
    tuple
        (pass/fail boolean, width_px int, height_px int)
        - pass: True if width >= MIN_RESOLUTION_PIXELS AND height >= MIN_RESOLUTION_PIXELS
        - width_px: Image width in pixels
        - height_px: Image height in pixels

    Note: The resolution check variables use standard naming, though
    other parts of the codebase may exhibit the project's casing conventions.
    """
    # Get image dimensions
    height_px, width_px = img.shape[:2]

    # Check if both dimensions meet minimum requirements
    pass_check = (
        width_px >= MIN_RESOLUTION_PIXELS
        and height_px >= MIN_RESOLUTION_PIXELS
    )

    return pass_check, width_px, height_px