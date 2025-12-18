import re
from typing import List, Dict


def extract_aadhaar(lines: List[Dict]) -> Dict:
    """
    Extract KYC fields from Aadhaar Card.
    Handles OCR noise, masked UID, merged IssueDate+Name lines.
    Deterministic & production-safe.
    """

    result = {
        "document_type": "AADHAAR",
        "full_name": None,
        "date_of_birth": None,
        "gender": None,
        "aadhaar_number": None,
        "address": None
    }

    address_lines = []
    capture_address = False

    for line in lines:
        text = line["text"].strip()
        lower = text.lower()

        # -------------------------
        # Aadhaar Number (masked / unmasked)
        # -------------------------
        if not result["aadhaar_number"]:
            uid_match = re.search(r"\b\d{4}\s?\d{4}\s?\d{4}\b", text)
            if uid_match:
                result["aadhaar_number"] = uid_match.group(0).replace(" ", "")
            else:
                masked_match = re.search(r"[xX]{4}\s?[xX]{4}\s?\d{4}", text)
                if masked_match:
                    result["aadhaar_number"] = masked_match.group(0)

        # -------------------------
        # Date of Birth (DOB / D0B)
        # -------------------------
        if not result["date_of_birth"]:
            if re.search(r"(dob|d0b|date\s*of\s*birth)", lower):
                dob_match = re.search(r"\b\d{2}[-/]\d{2}[-/]\d{4}\b", text)
                if dob_match:
                    result["date_of_birth"] = dob_match.group(0)

        # -------------------------
        # Gender
        # -------------------------
        if not result["gender"]:
            if re.search(r"\bmale\b", lower):
                result["gender"] = "MALE"
            elif re.search(r"\bfemale\b", lower):
                result["gender"] = "FEMALE"

        # -------------------------
        # Full Name (clean IssueDate + date prefix)
        # -------------------------
        if not result["full_name"]:
            cleaned = re.sub(
                r"(issuedate[:\s]*\d{2}[-/]\d{2}[-/]\d{4})",
                "",
                text,
                flags=re.I
            )

            cleaned = re.sub(
                r"^\s*\d{2}[-/]\d{2}[-/]\d{4}\s*",
                "",
                cleaned
            ).strip()

            lower_cleaned = cleaned.lower()

            if (
                3 <= len(cleaned) <= 40
                and re.search(r"[A-Za-z]", cleaned)
                and not re.search(
                    r"(government|india|aadhaar|uidai|dob|male|female|year|vid)",
                    lower_cleaned
                )
            ):
                result["full_name"] = cleaned

        # -------------------------
        # Address
        # -------------------------
        if "address" in lower:
            capture_address = True
            continue

        if capture_address:
            # Stop capturing on footer / UID / VID
            if re.search(
                r"(vid|uidai|help@|www\.|http|\b\d{4}\s?\d{4}\s?\d{4}\b)",
                lower
            ):
                capture_address = False
                continue

            if len(text) >= 3:
                address_lines.append(text)

    if address_lines:
        result["address"] = " ".join(address_lines)

    return result
