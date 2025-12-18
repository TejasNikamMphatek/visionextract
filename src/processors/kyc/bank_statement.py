import re
from typing import List, Dict


def extract_bank_statement(lines: List[Dict]) -> Dict:
    """
    Robust Bank Statement extractor.
    Handles OCR noise, compact formats, Indian statements.
    """

    result = {
        "document_type": "BANK_STATEMENT",
        "bank_name": None,
        "account_holder": None,
        "account_number": None,
        "ifsc": None,
        "pan": None,
        "statement_period": None,
        "opening_balance": None,
        "closing_balance": None,
        "total_debit": 0.0,
        "total_credit": 0.0,
        "transaction_count": 0
    }

    texts = [l["text"].strip() for l in lines if l["text"].strip()]
    header_zone = texts[:15]

    # --------------------------------------------------
    # BANK NAME (HEADER ONLY)
    # --------------------------------------------------
    for text in header_zone:
        upper = text.upper()
        if (
            "BANK" in upper
            and not re.search(r"\d", text)
            and len(text) <= 40
        ):
            result["bank_name"] = text
            break

    # --------------------------------------------------
    # ACCOUNT NUMBER
    # --------------------------------------------------
    for text in texts:
        m = re.search(r"\b\d{10,18}\b", text)
        if m:
            result["account_number"] = m.group(0)
            break

    # --------------------------------------------------
    # IFSC
    # --------------------------------------------------
    for text in texts:
        m = re.search(r"\b[A-Z]{4}0[A-Z0-9]{6}\b", text)
        if m:
            result["ifsc"] = m.group(0)
            break

    # --------------------------------------------------
    # PAN (LABELED ONLY)
    # --------------------------------------------------
    for text in texts:
        if "pan" in text.lower():
            m = re.search(r"\b[A-Z]{5}\d{4}[A-Z]\b", text)
            if m:
                result["pan"] = m.group(0)
                break

    # --------------------------------------------------
    # STATEMENT PERIOD
    # --------------------------------------------------
    for text in texts:
        m = re.search(
            r"from\s*[:\-]?\s*(\d{2}[-/]\d{2}[-/]\d{4}).*to\s*(\d{2}[-/]\d{2}[-/]\d{4})",
            text,
            re.I
        )
        if m:
            result["statement_period"] = {
                "from": m.group(1),
                "to": m.group(2)
            }
            break

    # --------------------------------------------------
    # OPENING & CLOSING BALANCE (OCR SAFE)
    # --------------------------------------------------
    for text in texts:
        lower = text.lower().replace(" ", "")

        if "openingbalance" in lower:
            amt = re.search(r"\b\d+\.\d{2}\b", text)
            if amt:
                result["opening_balance"] = float(amt.group(0))

        if "closingbalance" in lower:
            amt = re.search(r"\b\d+\.\d{2}\b", text)
            if amt:
                result["closing_balance"] = float(amt.group(0))

    # --------------------------------------------------
    # TRANSACTIONS
    # --------------------------------------------------
    for text in texts:
        # Date → transaction row
        if re.search(r"\b\d{2}[-/]\d{2}[-/]\d{4}\b", text):
            amounts = [float(a) for a in re.findall(r"\b\d+\.\d{2}\b", text)]

            if not amounts:
                continue

            result["transaction_count"] += 1

            # Heuristic:
            # Last amount = balance
            # Previous amount = debit OR credit
            if len(amounts) >= 2:
                txn_amt = amounts[-2]
            else:
                txn_amt = amounts[0]

            # Guess debit vs credit
            if "cr" in text.lower() or "credit" in text.lower():
                result["total_credit"] += txn_amt
            else:
                result["total_debit"] += txn_amt

    return result
