import re
from typing import Dict, List, Tuple


AmountPattern = re.compile(r"(?i)(?:total|amount|grand total)\D{0,10}(\$?\s?[\d,]+(?:\.\d{2})?)")
InvoiceNoPattern = re.compile(r"(?i)(?:invoice|inv\.?\s*no\.?|invoice\s*#)\D{0,5}([A-Z0-9-]+)")
DatePattern = re.compile(r"(?i)(\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b)")
EmailPattern = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PhonePattern = re.compile(r"(?:(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{2,4}\)?[\s-]?)?\d{3,4}[\s-]?\d{3,4})")


def _first_match(pattern: re.Pattern, text: str) -> Tuple[str, float, List[str]]:
    m = pattern.search(text)
    if not m:
        return "", 0.0, []
    val = m.group(1) if m.groups() else m.group(0)
    tokens = [t for t in m.group(0).split() if t]
    return val.strip(), 0.8, tokens


def extract_invoice(text: str) -> Dict:
    fields = {}
    inv_no, conf, ev = _first_match(InvoiceNoPattern, text)
    if inv_no:
        fields["invoice_no"] = {"value": inv_no, "confidence": conf, "evidence": ev}
    total, conf, ev = _first_match(AmountPattern, text)
    if total:
        fields["total_amount"] = {"value": total, "confidence": conf, "evidence": ev}
    date, conf, ev = _first_match(DatePattern, text)
    if date:
        fields["date"] = {"value": date, "confidence": conf, "evidence": ev}
    return fields


def extract_resume(text: str) -> Dict:
    fields = {}
    email, conf, ev = _first_match(EmailPattern, text)
    if email:
        fields["email"] = {"value": email, "confidence": conf, "evidence": ev}
    phone, conf, ev = _first_match(PhonePattern, text)
    if phone:
        fields["phone"] = {"value": phone, "confidence": conf, "evidence": ev}
    # Name heuristic: first line words
    first_line = text.strip().split("\n")[0][:80]
    if len(first_line.split()) <= 6:
        fields["name"] = {"value": first_line.strip(), "confidence": 0.6, "evidence": first_line.split()}
    return fields


def extract_report(text: str) -> Dict:
    fields = {}
    # Title as first headline-like line
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if lines:
        fields["title"] = {"value": lines[0][:120], "confidence": 0.5, "evidence": lines[0].split()[:6]}
    return fields


def extract_fields(doc_type: str, text: str) -> Dict:
    if doc_type == "invoice":
        return extract_invoice(text)
    if doc_type == "resume":
        return extract_resume(text)
    return extract_report(text)



