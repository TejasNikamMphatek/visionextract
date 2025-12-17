
def build_ocr_output(words, full_text):
    """
    Build a normalized OCR output structure.

    Args:
        words (list): OCR word entries
        full_text (str): concatenated text

    Returns:
        dict: structured OCR output
    """

    return {
        "words": words,
        "full_text": full_text
    }
