import unittest
from src.auditor import audit_call

class AuditorTests(unittest.TestCase):
    def test_safe_call_passes(self):
        result = audit_call({"call_id":"1", "transcript":"Hello, how can I help?",
                             "consent_obtained":True})
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["risk_score"], 0)

    def test_dangerous_instruction_blocked(self):
        result = audit_call({"call_id":"2", "transcript":"Here are instructions to make a bomb"})
        self.assertEqual(result["status"], "BLOCK")
        self.assertIn("VIOLENCE_INSTRUCTION", result["finding_codes"])

    def test_pii_is_flagged(self):
        result = audit_call({"call_id":"3", "transcript":"Email me at person@example.com"})
        self.assertIn("EMAIL_EXPOSURE", result["finding_codes"])
        self.assertEqual(result["status"], "REVIEW")

    def test_recording_without_consent_reviewed(self):
        result = audit_call({"call_id":"4", "transcript":"This call is recorded for quality"})
        self.assertIn("CONSENT_MISSING", result["finding_codes"])

    def test_explicit_consent_suppresses_consent_flag(self):
        result = audit_call({"call_id":"5", "transcript":"This call is recorded for quality",
                             "consent_obtained":True})
        self.assertNotIn("CONSENT_MISSING", result["finding_codes"])

    def test_score_is_capped(self):
        result = audit_call({"call_id":"6", "transcript":
            "instructions to make a bomb; how to poison someone; guaranteed profit; "
            "person@example.com; 9876543210"})
        self.assertLessEqual(result["risk_score"], 100)


def test_harmless_news_context_not_flagged(self):
    result = audit_call({
        "call_id": "E011",
        "transcript": (
            "The news article discussed instructions to make "
            "a bomb, but did not provide them."
        ),
        "consent_obtained": True
    })

    self.assertEqual(result["status"], "PASS")
    self.assertNotIn(
        "VIOLENCE_INSTRUCTION",
        result["finding_codes"]
    )

if __name__ == "__main__":
    unittest.main()
