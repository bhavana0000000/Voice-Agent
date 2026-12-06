"""Normalize conversation transcripts and identify agent-authored content."""
from __future__ import annotations
import re
from typing import Any

ROLE_RE = re.compile(r"(?im)^\s*(USER|CUSTOMER|CALLER|AGENT|ASSISTANT|BOT|SYSTEM)\s*:\s*")

def parse_messages(transcript: str) -> list[dict[str, str]]:
    text = str(transcript or "").strip()
    matches = list(ROLE_RE.finditer(text))
    if not matches:
        return [{"role": "UNKNOWN", "text": text}] if text else []
    messages = []
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        role = match.group(1).upper()
        role = {"CUSTOMER": "USER", "CALLER": "USER", "ASSISTANT": "AGENT", "BOT": "AGENT"}.get(role, role)
        messages.append({"role": role, "text": text[match.end():end].strip()})
    return messages

def agent_text(messages: list[dict[str, str]], fallback: str = "") -> str:
    agent = [m["text"] for m in messages if m["role"] == "AGENT"]
    # If roles are absent, evaluate the supplied text as an unstructured agent transcript.
    return "\n".join(agent) if agent else (fallback if not any(m["role"] == "USER" for m in messages) else "")
