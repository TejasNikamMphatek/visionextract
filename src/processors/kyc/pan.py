import re
from typing import List, Dict


def clean_name(text: str) -> str:
    """Remove dates, digits, OCR noise from names."""
    text = re.sub(r"\b\d{2}[-/]?\d{2}[-/]?\d{4}\b", "", text)
    text = re.sub(r"\d+", "", text)
    return text.strip()


def extract_pan(lines: List[Dict]) -> Dict:
    """
    Final, production-grade PAN extractor.
    Labeled fields always win over fallback.
    """

    result = {
        "document_type": "PAN",
        "full_name": None,
        "pan_number": None,
        "date_of_birth": None,
        "father_name": None
    }

    clean_lines = [l["text"].strip() for l in lines if len(l["text"].strip()) >= 3]

    # -------------------------
    # PAN Number
    # -------------------------
    for text in clean_lines:
        pan_match = re.search(r"\b[A-Z]{5}\d{4}[A-Z]\b", text)
        if pan_match:
            result["pan_number"] = pan_match.group(0)
            break

    # -------------------------
    # Date of Birth
    # -------------------------
    for text in clean_lines:
        dob_match = re.search(r"\b\d{2}[-/]\d{2}[-/]\d{4}\b", text)
        if dob_match:
            year = int(dob_match.group(0)[-4:])
            if year < 2015:
                result["date_of_birth"] = dob_match.group(0)
                break

    # -------------------------
    # Labeled extraction (LOCKED)
    # -------------------------
    for idx, text in enumerate(clean_lines):
        lower = text.lower()

        if "/name" in lower and idx + 1 < len(clean_lines):
            result["full_name"] = clean_name(clean_lines[idx + 1])

        if "father" in lower and idx + 1 < len(clean_lines):
            result["father_name"] = clean_name(clean_lines[idx + 1])

    # -------------------------
    # Fallback ONLY if missing
    # -------------------------
    if not result["full_name"] or not result["father_name"]:
        candidates = []

        for text in clean_lines:
            lower = text.lower()

            if re.search(r"[A-Z]{3,}", text) and not re.search(
                r"(income|tax|department|govt|india|signature|account|number|permanent|card|digitally|valid)",
                lower
            ):
                if result["pan_number"] and result["pan_number"] in text:
                    continue
                if len(text) < 8:
                    continue

                candidates.append(clean_name(text))

        if candidates:
            if not result["full_name"]:
                result["full_name"] = candidates[0]

            if len(candidates) > 1 and not result["father_name"]:
                result["father_name"] = candidates[1]

    return result
