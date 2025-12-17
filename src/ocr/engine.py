import uuid
import cv2
import numpy as np
from rapidocr_onnxruntime import RapidOCR

from src.config.settings import MIN_WORD_CONFIDENCE

# Initialize OCR once (important for performance)
ocr = RapidOCR()


def run_ocr(image_np: np.ndarray):
    """
    Runs OCR using RapidOCR.

    Args:
        image_np (np.ndarray): OpenCV image (BGR or grayscale)

    Returns:
        words (list): list of dicts {id, text, confidence, bbox}
        full_text (str): concatenated OCR text
    """

    # Ensure BGR image
    if image_np.ndim == 2:
        image_np = cv2.cvtColor(image_np, cv2.COLOR_GRAY2BGR)

    result, _ = ocr(image_np)

    words = []

    for box, text, score in result:
        confidence = float(score)

        if confidence < MIN_WORD_CONFIDENCE:
            continue

        box = np.array(box)

        x_min = int(box[:, 0].min())
        y_min = int(box[:, 1].min())
        x_max = int(box[:, 0].max())
        y_max = int(box[:, 1].max())

        words.append({
            "id": f"w_{uuid.uuid4().hex[:8]}",
            "text": text,
            "confidence": round(confidence, 3),
            "bbox": [x_min, y_min, x_max, y_max]
        })

    full_text = " ".join(word["text"] for word in words)

    return words, full_text
