import re
from typing import List, Dict


def extract_driving_license(lines: List[Dict]) -> Dict:
    """
    Extract KYC fields from an Indian Driving License.
    Handles multi-line Issue Date / Validity patterns.
    """

    result = {
        "document_type": "DRIVING_LICENSE",
        "full_name": None,
        "date_of_birth": None,
        "document_number": None,
        "issue_date": None,
        "expiry_date": None,
        "address": None
    }

    address_lines = []
    capture_address = False

    for idx, line in enumerate(lines):
        text = line["text"].strip()
        lower = text.lower()

        # -------------------------
        # DL Number
        # -------------------------
        if not result["document_number"]:
            dl_match = re.search(r"\b[A-Z]{2}\d{13,16}\b", text)
            if dl_match:
                result["document_number"] = dl_match.group(0)

        # -------------------------
        # Name
        # -------------------------
        if not result["full_name"] and "name" in lower:
            name = text.split(":", 1)[-1].strip()
            if len(name) > 3:
                result["full_name"] = name

        # -------------------------
        # Date of Birth
        # -------------------------
        if not result["date_of_birth"] and re.search(r"(date\s*of\s*birth|dob)", lower):
            dob_match = re.search(r"\b\d{2}[-/]\d{2}[-/]\d{4}\b", text)
            if dob_match:
                result["date_of_birth"] = dob_match.group(0)

        # -------------------------
        # Issue / Expiry dates (multi-line)
        # -------------------------
        if "issuedate" in lower or "validity" in lower:
            if idx + 1 < len(lines):
                next_text = lines[idx + 1]["text"]
                dates = re.findall(r"\b\d{2}[-/]\d{2}[-/]\d{4}\b", next_text)

                if len(dates) >= 1 and not result["issue_date"]:
                    result["issue_date"] = dates[0]

                if len(dates) >= 2 and not result["expiry_date"]:
                    result["expiry_date"] = dates[1]

        # -------------------------
        # Address
        # -------------------------
        if "address" in lower:
            capture_address = True
            continue

        if capture_address:
            if len(text) < 3:
                capture_address = False
            else:
                address_lines.append(text)

    if address_lines:
        result["address"] = " ".join(address_lines)

    return result
