from typing import List, Dict
import re


def detect_document_type(lines: List[Dict]) -> str:
    """
    FINAL classifier
    - Bank Statement logic UNCHANGED
    - Electricity Bill logic STRONGER and evaluated BEFORE bank
    """

    full_text = " ".join(l["text"].lower() for l in lines)

    # =====================================================
    # 1️⃣ ELECTRICITY BILL (STRONG & PRIORITY)
    # =====================================================
    electricity_strong_keywords = [
        "electricity",
        "consumer number",
        "consumer no",
        "bill month",
        "bill period",
        "metered units",
        "billed units",
        "tariff",
        "type of supply",
        "meter no",
        "current bill",
        "bill amount",
        "due date",
        "supply date"
    ]

    electricity_provider_keywords = [
        "tata power",
        "mahadiscom",
        "msedcl",
        "mseb",
        "best",
        "adani electricity",
        "torrent power"
    ]

    electricity_score = sum(
        1 for k in electricity_strong_keywords if k in full_text
    )

    has_provider = any(p in full_text for p in electricity_provider_keywords)

    # 🔐 Either strong structure OR known provider
    if electricity_score >= 3 or has_provider:
        return "ELECTRICITY_BILL"

    # =====================================================
    # 2️⃣ BANK STATEMENT (STRICT + SAFE)  ❌ UNCHANGED
    # =====================================================
    bank_identity_keywords = [
        "bank",
        "statement of",
        "ifsc",
        "micr",
        "account no",
        "account number",
        "branch"
    ]

    transaction_keywords = [
        "opening balance",
        "closing balance",
        "debit",
        "credit",
        "transaction",
        "tran date",
        "balance"
    ]

    has_bank_identity = any(k in full_text for k in bank_identity_keywords)
    has_transactions = any(k in full_text for k in transaction_keywords)

    if has_bank_identity and has_transactions:
        return "BANK_STATEMENT"

    # =====================================================
    # 3️⃣ PASSPORT
    # =====================================================
    if any(k in full_text for k in [
        "passport",
        "republic of india",
        "place of birth",
        "date of issue",
        "date of expiry",
        "p<ind"
    ]):
        return "PASSPORT"

    # =====================================================
    # 4️⃣ DRIVING LICENSE
    # =====================================================
    if any(k in full_text for k in [
        "driving licence",
        "driving license",
        "dl no",
        "licence no",
        "transport"
    ]):
        return "DRIVING_LICENSE"

    # =====================================================
    # 5️⃣ AADHAAR
    # =====================================================
    if any(k in full_text for k in [
        "aadhaar",
        "uidai",
        "unique identification"
    ]):
        return "AADHAAR"

   
    # =====================================================
    # 6️⃣ PAN CARD (HARDENED – OCR SAFE)
    # =====================================================

    # ✅ STRONG SIGNAL: PAN number pattern
    for l in lines:
        if re.search(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", l["text"]):
            return "PAN"

    # ✅ OCR-noisy keyword support
    if any(k in full_text for k in [
        "income tax",
        "incometax",
        "income tax department",
        "permanent account",
        "perrnanentaccount",
        "perrnanentaccountnun",
        "pan application"
    ]):
        return "PAN"

   

    # =====================================================
    # 7️⃣ VOTER ID (HARDENED)
    # =====================================================
    # Strong EPIC number pattern
    for l in lines:
        if re.search(r"\b[A-Z]{3}\d{7}\b", l["text"]):
            return "VOTER_ID"

    if any(k in full_text for k in [
        "election commission",
        "electioncommission",
        "election commission of india",
        "voter id",
        "elector",
        "epic no",
        "father's name",
        "gender"
    ]):
        return "VOTER_ID"

    return "UNKNOWN"
