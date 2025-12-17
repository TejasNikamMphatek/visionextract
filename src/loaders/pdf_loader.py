import os
import cv2
import numpy as np
from pdf2image import convert_from_path

from src.config.settings import PDF_DPI, SUPPORTED_PDF_EXTENSIONS


def pdf_to_images(path: str):
    """
    Convert a PDF into a list of OpenCV images (BGR).

    Args:
        path (str): Path to PDF file

    Returns:
        List[np.ndarray]: List of page images
    """

    if not os.path.exists(path):
        raise ValueError(f"PDF file not found: {path}")

    ext = os.path.splitext(path)[1].lower()
    if ext not in SUPPORTED_PDF_EXTENSIONS:
        raise ValueError(f"Unsupported PDF format: {ext}")

    pages = convert_from_path(path, dpi=PDF_DPI)
    images = []

    for page in pages:
        img = np.array(page)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        images.append(img)

    return images
