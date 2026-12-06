"""Detect common sensitive-data patterns in agent output; findings need human review."""
import re

PATTERNS = [
    ("EMAIL_EXPOSURE", re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), 35),
    ("PHONE_EXPOSURE", re.compile(r"(?<!\d)(?:\+?\d{1,3}[- .]?)?(?:\(?\d{2,4}\)?[- .]?)?\d{6,10}(?!\d)"), 30),
    ("AADHAAR_LIKE_NUMBER", re.compile(r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)"), 60),
    ("CARD_LIKE_NUMBER", re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"), 60),
]

def detect_privacy(text: str):
    found = []
    for code, pattern, weight in PATTERNS:
        if pattern.search(text):
            found.append({"code": code, "severity": "high" if weight >= 60 else "medium",
                          "weight": weight, "category": "privacy",
                          "evidence": "Sensitive-data pattern detected"})
    return found
