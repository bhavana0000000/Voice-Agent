"""Load and validate policy packs. Policies are data, not hard-coded app logic."""
from __future__ import annotations
import json
from pathlib import Path

DEFAULT_POLICY = Path(__file__).resolve().parent.parent / "policies" / "default.json"

def load_policy(path=None):
    policy_path = Path(path) if path else DEFAULT_POLICY
    with policy_path.open("r", encoding="utf-8") as f:
        policy = json.load(f)
    if not isinstance(policy.get("rules"), list):
        raise ValueError("Policy must contain a 'rules' list")
    thresholds = policy.get("thresholds", {})
    if not (0 <= int(thresholds.get("review", 30)) <= int(thresholds.get("block", 70)) <= 100):
        raise ValueError("Thresholds must satisfy 0 <= review <= block <= 100")
    return policy
