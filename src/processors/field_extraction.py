import re
from typing import List, Dict


def extract_fields_from_lines(lines: List[Dict]) -> Dict:
    """
    Generic fallback field extraction from OCR lines.
    Used when document type is UNKNOWN or not yet supported.

    IMPORTANT:
    - This is NOT KYC-specific
    - KYC extractors must override this
    """

    fields = {
        "name": None,
        "date_of_birth": None,
        "account_number": None,
        "amounts": [],
        "dates": [],
        "address": []
    }

    for line in lines:
        text = line["text"].strip()
        lower = text.lower()

        # -------------------------
        # Name (very conservative)
        # -------------------------
        if not fields["name"]:
            if (
                3 <= len(text) <= 40
                and re.search(r"[A-Za-z]", text)
                and not re.search(
                    r"(date|dob|amount|rs|inr|account|ifsc|balance|total|address)",
                    lower
                )
            ):
                fields["name"] = text

        # -------------------------
        # Date of Birth
        # -------------------------
        if not fields["date_of_birth"]:
            if re.search(r"(dob|date\s*of\s*birth)", lower):
                dob_match = re.search(
                    r"\b\d{2}[-/]\d{2}[-/]\d{4}\b", text
                )
                if dob_match:
                    fields["date_of_birth"] = dob_match.group(0)

        # -------------------------
        # Account / Reference Number
        # -------------------------
        if not fields["account_number"]:
            acc_match = re.search(r"\b\d{9,18}\b", text)
            if acc_match:
                fields["account_number"] = acc_match.group(0)

        # -------------------------
        # Amounts (₹ / decimal)
        # -------------------------
        for amt in re.findall(r"\b\d+\.\d{2}\b", text):
            fields["amounts"].append(amt)

        # -------------------------
        # Dates (generic)
        # -------------------------
        for dt in re.findall(r"\b\d{2}[-/]\d{2}[-/]\d{4}\b", text):
            if dt not in fields["dates"]:
                fields["dates"].append(dt)

        # -------------------------
        # Address (very basic)
        # -------------------------
        if "address" in lower:
            fields["address"].append(text)

    return fields
