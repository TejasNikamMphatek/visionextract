import cv2
import os

from src.config.settings import (
    ENABLE_PREPROCESSING,
    SAVE_PREPROCESSED_IMAGES,
    PREPROCESSED_OUTPUT_DIR,
)
from src.utils.file_utils import ensure_dir


def preprocess_for_rapidocr(image, filename: str = None):
    """
    Light preprocessing for RapidOCR.
    Keeps image natural (NO thresholding).

    Steps:
    - BGR → Grayscale
    - Histogram equalization
    - Grayscale → BGR

    Args:
        image (np.ndarray): OpenCV BGR image
        filename (str): optional filename for debug save

    Returns:
        np.ndarray: preprocessed BGR image
    """

    if not ENABLE_PREPROCESSING:
        return image

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Light contrast normalization
    gray = cv2.equalizeHist(gray)

    # Back to BGR (RapidOCR requirement)
    final_img = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    if SAVE_PREPROCESSED_IMAGES and filename:
        ensure_dir(PREPROCESSED_OUTPUT_DIR)
        out_path = os.path.join(
            PREPROCESSED_OUTPUT_DIR, f"rapid_{filename}"
        )
        cv2.imwrite(out_path, final_img)

    return final_img
