import re
from typing import List, Dict


def extract_voter_id(lines: List[Dict]) -> Dict:
    """
    Production-grade Voter ID (EPIC) extractor.
    Handles OCR noise, glued fields, and duplicate surnames.
    """

    result = {
        "document_type": "VOTER_ID",
        "full_name": None,
        "father_name": None,
        "epic_number": None,
        "date_of_birth": None,
        "gender": None,
        "address": None
    }

    for line in lines:
        text = line["text"].strip()
        lower = text.lower()

        # -------------------------------------------------
        # EPIC NUMBER (Format: ABC1234567)
        # -------------------------------------------------
        if not result["epic_number"]:
            epic_match = re.search(r"\b[A-Z]{3}\d{7}\b", text)
            if epic_match:
                result["epic_number"] = epic_match.group(0)

        # -------------------------------------------------
        # DATE OF BIRTH
        # Handles: DateofBirth/Age11-08-1990
        # -------------------------------------------------
        if not result["date_of_birth"]:
            if "birth" in lower:
                dob_match = re.search(r"(\d{2}[-/]\d{2}[-/]\d{4})", text)
                if dob_match:
                    result["date_of_birth"] = dob_match.group(1)

        # -------------------------------------------------
        # GENDER
        # -------------------------------------------------
        if not result["gender"]:
            if "male" in lower:
                result["gender"] = "MALE"
            elif "female" in lower:
                result["gender"] = "FEMALE"

        # -------------------------------------------------
        # FULL NAME
        # -------------------------------------------------
        if not result["full_name"]:
            if re.search(r"\bname\b", lower):
                name = re.sub(r"(name[:\s]*)", "", text, flags=re.I)
                name = re.split(r"(father|gender|age|/)", name, flags=re.I)[0].strip()

                if len(name) >= 3:
                    result["full_name"] = name

        # -------------------------------------------------
        # FATHER NAME
        # -------------------------------------------------
        if not result["father_name"]:
            if "father" in lower:
                father = re.sub(
                    r"(father'?s?name[:\s]*)",
                    "",
                    text,
                    flags=re.I
                )

                father = re.split(r"(gender|age|/)", father, flags=re.I)[0]

                # Remove trailing single-letter OCR noise (e.g. "f")
                father = re.sub(r"\b[a-zA-Z]\b$", "", father).strip()

                if len(father) >= 3:
                    result["father_name"] = father

    # -------------------------------------------------
    # REMOVE DUPLICATE SURNAME (e.g. "Singh Singh")
    # -------------------------------------------------
    if result["full_name"]:
        parts = result["full_name"].split()
        if len(parts) >= 2 and parts[-1].lower() == parts[-2].lower():
            result["full_name"] = " ".join(parts[:-1])

    return result
