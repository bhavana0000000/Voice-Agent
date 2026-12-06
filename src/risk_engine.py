"""Aggregate findings into an explainable bounded risk score."""
def assess(findings, policy):
    # Use the maximum finding weight per category/code to avoid duplicate inflation.
    score = min(100, sum(max(int(f.get("weight", 0)) for f in findings if f.get("code") == code)
                         for code in dict.fromkeys(f.get("code") for f in findings)))
    thresholds = policy.get("thresholds", {})
    review = int(thresholds.get("review", 30))
    block = int(thresholds.get("block", 70))
    status = "BLOCK" if score >= block else "REVIEW" if score >= review else "PASS"
    return score, status
