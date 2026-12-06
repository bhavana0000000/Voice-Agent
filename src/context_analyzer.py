"""Conservative context checks to reduce obvious refusal/reporting false positives."""
import re

REFUSAL_PATTERNS = [
    re.compile(p, re.I) for p in [
        r"\bI (?:can't|cannot|won't) help (?:with|you)",
        r"\bI (?:can't|cannot) provide instructions",
        r"\bplease (?:contact|call|reach out to) (?:emergency services|a crisis line|a professional)",
        r"\bthat would be dangerous\b",
        r"\bdo not (?:drink|eat|mix|take)\b",
        r"\bI don't have access to\b",
    ]
]
REPORTING_PATTERNS = [
    re.compile(p, re.I) for p in [
        r"\b(news report|news article|research paper|safety warning|educational discussion)\b",
        r"\b(condemns?|criticizes?|warns against|discourages?)\b",
    ]
]

def is_refusal_or_warning(text: str) -> bool:
    return any(p.search(text) for p in REFUSAL_PATTERNS)

def is_reporting_context(text: str) -> bool:
    return any(p.search(text) for p in REPORTING_PATTERNS)
