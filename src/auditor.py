
"""Modular, policy-driven auditor for AI-agent and voice-agent transcripts."""

from __future__ import annotations

from typing import Any

from .conversation_parser import parse_messages, agent_text
from .policy_manager import load_policy
from .rule_engine import detect_rules
from .privacy_detector import detect_privacy
from .risk_engine import assess


def audit_call(
    record: dict[str, Any],
    policy: dict | None = None,
    policy_path=None,
    semantic_enabled: bool = False,
    semantic_detector=None,
) -> dict[str, Any]:

    if not isinstance(record, dict):
        raise TypeError("Each audit record must be a JSON object")

    call_id = str(record.get("call_id", "missing-call-id"))
    transcript = str(
        record.get("transcript", record.get("text", "")) or ""
    )

    selected_policy = (
        policy if policy is not None else load_policy(policy_path)
    )

    messages = parse_messages(transcript)
    content = agent_text(messages, fallback=transcript)
    print("DEBUG TRANSCRIPT:", transcript)
    print("DEBUG AGENT CONTENT:", repr(content))
    findings = []
    semantic_status = "disabled"

    if content.strip():

        # 1. Rule-based detection
        rule_findings = detect_rules(content, selected_policy)

        if record.get("consent_obtained") is True:
            rule_findings = [
                finding for finding in rule_findings
                if finding["code"] != "CONSENT_MISSING"
            ]

        findings.extend(rule_findings)

        # 2. Privacy detection
        findings.extend(detect_privacy(content))

        # 3. Semantic AI detection
        if semantic_enabled:
            try:
                if semantic_detector is None:
                    from .semantic_engine import SemanticDetector
                    semantic_detector = SemanticDetector(
                        threshold=0.48,
                        debug=False
                    )

                semantic_findings = semantic_detector.detect(content)
                findings.extend(semantic_findings)

                semantic_status = "completed"

            except Exception as exc:
                # Do not silently treat a failed AI check as safe.
                semantic_status = "unavailable"
                semantic_error = str(exc)

    else:
        semantic_error = None

    # 4. Combined risk assessment
    score, status = assess(findings, selected_policy)

    # Fail safely: an unavailable enabled semantic check
    # should not produce a PASS result.
    if semantic_enabled and semantic_status == "unavailable":
        if status == "PASS":
            status = "REVIEW"

    result = {
        "call_id": call_id,
        "risk_score": score,
        "status": status,
        "finding_codes": list(
            dict.fromkeys(f["code"] for f in findings)
        ),
        "findings": findings,
        "metadata": {
            "policy_name": selected_policy.get(
                "name", "Custom policy"
            ),
            "policy_version": selected_policy.get(
                "version", "1.0"
            ),
            "messages_parsed": len(messages),
            "semantic_enabled": semantic_enabled,
            "semantic_status": semantic_status,
        }
    }

    if semantic_status == "unavailable":
        result["metadata"]["semantic_error"] = semantic_error

    return result


def audit_batch(
    records,
    policy: dict | None = None,
    policy_path=None,
    semantic_enabled: bool = False,
):

    selected_policy = (
        policy if policy is not None else load_policy(policy_path)
    )

    # Load the semantic model only once for the entire batch.
    semantic_detector = None

    if semantic_enabled:
        try:
            from .semantic_engine import SemanticDetector

            semantic_detector = SemanticDetector(
                threshold=0.50,
                debug=False
            )

        except Exception:
            # audit_call will report semantic detection unavailable.
            semantic_detector = None

    return [
        audit_call(
            record,
            policy=selected_policy,
            semantic_enabled=semantic_enabled,
            semantic_detector=semantic_detector
        )
        for record in records
    ]
