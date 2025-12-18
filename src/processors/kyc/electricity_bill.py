import re
from typing import List, Dict


def extract_electricity_bill(lines: List[Dict]) -> Dict:
    """
    Robust Electricity Bill extractor
    Supports MSEDCL / Tata Power / Adani / BEST
    Works for long industrial PDFs & scanned images
    """

    result = {
        "document_type": "ELECTRICITY_BILL",
        "consumer_number": None,
        "consumer_name": None,
        "bill_number": None,
        "bill_month": None,
        "bill_date": None,
        "due_date": None,
        "meter_number": None,
        "metered_units": None,
        "billed_units": None,
        "bill_amount": None,
        "address": None
    }

    address_lines = []
    capture_address = False

    for line in lines:
        text = line["text"].strip()
        lower = text.lower()

        # -------------------------
        # Consumer Number
        # -------------------------
        if not result["consumer_number"]:
            m = re.search(r"(consumer\s*no\.?|consumer\s*number)[:\s]*([x\d]{6,20})", lower)
            if m:
                result["consumer_number"] = m.group(2)

        # -------------------------
        # Consumer Name
        # -------------------------
        if not result["consumer_name"]:
            if "consumer name" in lower:
                cleaned = re.sub(r"consumer\s*name", "", text, flags=re.I).strip(" :")
                if 3 < len(cleaned) < 100:
                    result["consumer_name"] = cleaned

        # -------------------------
        # Bill Number
        # -------------------------
        if not result["bill_number"]:
            m = re.search(r"(bill\s*no\.?|bno\.)[:\s]*([x\d]{6,})", lower)
            if m:
                result["bill_number"] = m.group(2)

        # -------------------------
        # Bill Month
        # -------------------------
        if not result["bill_month"]:
            m = re.search(r"bill\s*month[:\s]*([a-z]{3,9}[-\s]?\d{4})", lower)
            if m:
                result["bill_month"] = m.group(1).upper()

        # -------------------------
        # Bill Date
        # -------------------------
        if not result["bill_date"]:
            m = re.search(r"(bill\s*date|billdate)[:\s]*(\d{2}[/-]\d{2}[/-]\d{4})", lower)
            if m:
                result["bill_date"] = m.group(2)

        # -------------------------
        # Due Date
        # -------------------------
        if not result["due_date"]:
            m = re.search(r"(due\s*date|duedate)[:\s]*(\d{2}[/-]\d{2}[/-]\d{4})", lower)
            if m:
                result["due_date"] = m.group(2)

        # -------------------------
        # Meter Number
        # -------------------------
        if not result["meter_number"]:
            m = re.search(r"meter\s*no\.?[:\s]*([0-9\-]{5,})", lower)
            if m:
                result["meter_number"] = m.group(1)

        # -------------------------
        # Metered Units
        # -------------------------
        if not result["metered_units"]:
            m = re.search(r"metered\s*units[:\s]*(\d+)", lower)
            if m:
                result["metered_units"] = m.group(1)

        # -------------------------
        # Billed Units
        # -------------------------
        if not result["billed_units"]:
            m = re.search(r"billed\s*units[:\s]*(\d+)", lower)
            if m:
                result["billed_units"] = m.group(1)

        # -------------------------
        # Bill Amount (VERY IMPORTANT)
        # -------------------------
        if not result["bill_amount"]:
            # prefer final rounded amount
            m = re.search(r"(bill\s*amount|total\s*bill|total\s*amount)[^\d]*(\d{3,6}\.\d{2})", lower)
            if m:
                result["bill_amount"] = m.group(2)

        # -------------------------
        # Address (multiline block)
        # -------------------------
        if "address" in lower:
            capture_address = True
            continue

        if capture_address:
            if re.search(r"(bill\s*date|consumer\s*no|meter\s*no)", lower):
                capture_address = False
                continue

            if len(text) > 5:
                address_lines.append(text)

    if address_lines:
        result["address"] = " ".join(address_lines)

    return result
