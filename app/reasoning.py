from typing import Dict, Tuple


def _parse_amount(value: str) -> float:
    try:
        cleaned = value.replace("$", "").replace(",", "").strip()
        return float(cleaned)
    except Exception:
        return 0.0


def invoice_checks(fields: Dict) -> Tuple[str, float, str]:
    total_val = fields.get("total_amount", {}).get("value") if fields else None
    if not total_val:
        return "Review", 0.4, "Missing total amount"
    amount = _parse_amount(total_val)
    if amount <= 0:
        return "Review", 0.5, "Non-positive total amount"
    return "Valid", 0.8, f"Total parsed: {amount:.2f}"


def resume_checks(fields: Dict) -> Tuple[str, float, str]:
    has_contact = "email" in fields or "phone" in fields
    return ("Valid" if has_contact else "Review", 0.7 if has_contact else 0.4, "Contact info present" if has_contact else "Missing contact info")


def report_checks(fields: Dict) -> Tuple[str, float, str]:
    has_title = "title" in fields
    return ("Valid" if has_title else "Review", 0.6 if has_title else 0.4, "Title detected" if has_title else "Missing title")


def reason_about(doc_type: str, fields: Dict) -> Tuple[str, float, str]:
    if doc_type == "invoice":
        return invoice_checks(fields)
    if doc_type == "resume":
        return resume_checks(fields)
    return report_checks(fields)



