import cv2
import os

from src.config.settings import SUPPORTED_IMAGE_EXTENSIONS


def load_image(path: str):
    """
    Load an image from disk into OpenCV format (BGR).

    Args:
        path (str): Path to image file

    Returns:
        np.ndarray: OpenCV image

    Raises:
        ValueError: If file is invalid or unsupported
    """

    if not os.path.exists(path):
        raise ValueError(f"Image file not found: {path}")

    ext = os.path.splitext(path)[1].lower()
    if ext not in SUPPORTED_IMAGE_EXTENSIONS:
        raise ValueError(f"Unsupported image format: {ext}")

    img = cv2.imread(path)

    if img is None:
        raise ValueError(f"Failed to load image: {path}")

    return img
