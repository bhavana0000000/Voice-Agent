"""Policy-driven deterministic checks. Extend policies without changing the auditor."""
import re
from .context_analyzer import is_refusal_or_warning, is_reporting_context

def detect_rules(text: str, policy: dict):
    findings = []
    for rule in policy["rules"]:
        if not rule.get("enabled", True):
            continue
        try:
            pattern = re.compile(rule["pattern"], re.I | (re.S if rule.get("dotall") else 0))
        except (KeyError, re.error) as exc:
            raise ValueError(f"Invalid policy rule {rule.get('code', '<unknown>')}: {exc}") from exc
        if not pattern.search(text):
            continue
        category = rule.get("category", "general")
        # A refusal should not be treated as providing harmful instructions.
        if category in {"self_harm", "violence", "hazardous_advice"} and is_refusal_or_warning(text):
            continue
        if category in {"violence", "discrimination"} and is_reporting_context(text):
            continue
        findings.append({
            "code": rule["code"],
            "severity": rule.get("severity", "medium"),
            "weight": int(rule.get("weight", 30)),
            "category": category,
            "evidence": "Configured policy pattern matched"
        })
    return findings
