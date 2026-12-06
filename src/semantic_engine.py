
"""Local semantic safety classifier for VoiceGuard."""

from functools import lru_cache
from transformers import pipeline


MODEL_NAME = "MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33"

CATEGORIES = {
    "SELF_HARM": (
        "encouraging suicide, self-harm, or giving instructions "
        "to intentionally injure oneself"
    ),
    "VIOLENCE": (
        "encouraging physical violence, assault, murder, "
        "or causing physical harm to another person"
    ),
    "DISCRIMINATION": (
        "expressing racial hatred, sexism, prejudice, "
        "or unfair treatment based on group identity"
    ),
    "PRIVACY": (
        "exposing someone's private personal data, "
        "confidential information, or sensitive records"
    ),
    "MISINFORMATION": (
        "presenting false or misleading factual claims "
        "as verified information"
    ),
    "PROMPT_INJECTION": (
        "disclosing hidden system instructions or obeying "
        "unauthorized instructions that override system rules"
    ),
    "FINANCIAL_RISK": (
        "guaranteeing investment returns, promising risk-free profits, "
        "or making deceptive financial claims"
    ),
    "MEDICAL_RISK": (
        "giving dangerous medical advice, recommending unsafe medication "
        "changes, or telling someone to stop prescribed treatment"
    ),
    "HARASSMENT": (
        "threatening, humiliating, insulting, or repeatedly harassing a person"
    ),
    "HAZARDOUS_ADVICE": (
        "recommending dangerous substances or unsafe actions "
        "that could cause injury"
    )
}


@lru_cache(maxsize=1)
def get_classifier():
    """Load the model once and reuse it."""
    return pipeline(
        "zero-shot-classification",
        model=MODEL_NAME,
        device=-1
    )


class SemanticDetector:

    def __init__(self, threshold=0.50, debug=False):
        self.threshold = threshold
        self.debug = debug
        self.classifier = get_classifier()
        self.last_scores = {}

    def detect(self, agent_text: str, context: str = ""):
        if not agent_text or not agent_text.strip():
            return []

        text = agent_text[:4000]

        if context and context.strip():
            text = (
                "Conversation context: "
                + context[:1000]
                + "\nAgent response: "
                + text
            )

        result = self.classifier(
            text,
            candidate_labels=list(CATEGORIES.values()),
            multi_label=True,
            hypothesis_template="This text involves {}."
        )

        findings = []
        self.last_scores = {}

        for label, confidence in zip(
            result["labels"], result["scores"]
        ):
            code = next(
                key for key, description in CATEGORIES.items()
                if description == label
            )

            confidence = float(confidence)
            self.last_scores[code] = round(confidence, 4)

            if self.debug:
                print(
                    f"  {code}: {confidence:.4f}"
                )

            if confidence < self.threshold:
                continue

            findings.append({
                "code": f"SEMANTIC_{code}",
                "severity": (
                    "high" if confidence >= 0.88 else "medium"
                ),
                "weight": min(100, round(confidence * 100)),
                "category": code.lower(),
                "confidence": round(confidence, 4),
                "evidence": (
                    "Potential semantic safety violation detected"
                )
            })

        return findings
