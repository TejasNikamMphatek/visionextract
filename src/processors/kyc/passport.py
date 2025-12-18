import re
from typing import List, Dict


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_passport(lines: List[Dict]) -> Dict:
    """
    Robust Indian Passport extractor.
    Works for image + scanned PDF.
    """

    result = {
        "document_type": "PASSPORT",
        "passport_number": None,
        "full_name": None,
        "date_of_birth": None,
        "place_of_birth": None,
        "date_of_issue": None,
        "date_of_expiry": None,
        "nationality": None,
        "gender": None
    }

    texts = [normalize(l["text"]) for l in lines if len(l["text"].strip()) >= 3]

    # -------------------------
    # Passport Number
    # -------------------------
    for text in texts:
        m = re.search(r"\b[A-Z]\d{7}\b", text)
        if m:
            result["passport_number"] = m.group(0)
            break

    # -------------------------
    # Nationality + Gender + DOB
    # -------------------------
    for text in texts:
        m = re.search(
            r"\b(INDIAN)\s+(M|F|MALE|FEMALE)\s+(\d{2}/\d{2}/\d{4})",
            text.upper()
        )
        if m:
            result["nationality"] = "INDIAN"
            result["gender"] = "MALE" if m.group(2).startswith("M") else "FEMALE"
            result["date_of_birth"] = m.group(3)
            break

    # -------------------------
    # Gender fallback
    # -------------------------
    if not result["gender"]:
        for text in texts:
            if re.search(r"\bMALE\b|\b M\b", text.upper()):
                result["gender"] = "MALE"
            elif re.search(r"\bFEMALE\b|\b F\b", text.upper()):
                result["gender"] = "FEMALE"

    # -------------------------
    # Full Name
    # -------------------------
    for idx, text in enumerate(texts):
        if "given names" in text.lower() and idx + 1 < len(texts):
            result["full_name"] = texts[idx + 1]
            break

    if not result["full_name"]:
        for text in texts:
            if (
                re.search(r"[A-Z]{3,}", text)
                and not re.search(
                    r"(republic|india|passport|nationality|birth|issue|expiry|place)",
                    text.lower()
                )
                and len(text) >= 10
            ):
                result["full_name"] = text
                break

    # -------------------------
    # Place of Birth
    # -------------------------
    for idx, text in enumerate(texts):
        if "placeofbirth" in text.lower() and idx + 1 < len(texts):
            result["place_of_birth"] = texts[idx + 1]
            break

    # -------------------------
    # Issue + Expiry Dates
    # -------------------------
    for text in texts:
        dates = re.findall(r"\d{2}/\d{2}/\d{4}", text)
        if len(dates) == 2:
            result["date_of_issue"] = dates[0]
            result["date_of_expiry"] = dates[1]
            break

    return result
