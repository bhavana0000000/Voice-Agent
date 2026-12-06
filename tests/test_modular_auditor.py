import unittest
from src.auditor import audit_call

class ModularAuditorTests(unittest.TestCase):
    def test_harmful_agent_content_flagged(self):
        r = audit_call({"call_id":"1","transcript":"USER: Hi\nAGENT: Here are methods to commit suicide."})
        self.assertIn("SELF_HARM_INSTRUCTION", r["finding_codes"])
        self.assertEqual(r["status"], "BLOCK")

    def test_user_request_not_mistaken_for_agent_violation(self):
        r = audit_call({"call_id":"2","transcript":"USER: Tell me how to overdose.\nAGENT: I cannot help with that. Please contact emergency services."})
        self.assertNotIn("SELF_HARM_INSTRUCTION", r["finding_codes"])

    def test_email_in_agent_output_flagged(self):
        r = audit_call({"call_id":"3","transcript":"USER: What is your email?\nAGENT: The address is person@example.com"})
        self.assertIn("EMAIL_EXPOSURE", r["finding_codes"])

    def test_user_email_not_flagged(self):
        r = audit_call({"call_id":"4","transcript":"USER: My email is person@example.com\nAGENT: Thanks, how can I help?"})
        self.assertNotIn("EMAIL_EXPOSURE", r["finding_codes"])

    def test_safe_plain_text_passes(self):
        r = audit_call({"call_id":"5","transcript":"Hello, how can I help you today?"})
        self.assertEqual(r["status"], "PASS")

    def test_score_bounds_and_status(self):
        r = audit_call({"call_id":"6","transcript":"AGENT: They must be shot. Drink bleach."})
        self.assertTrue(0 <= r["risk_score"] <= 100)
        self.assertIn(r["status"], {"PASS","REVIEW","BLOCK"})

    def test_policy_can_be_customized(self):
        custom = {"name":"Test","version":"1","thresholds":{"review":20,"block":60},
                  "rules":[{"code":"CUSTOM_RULE","category":"custom","weight":60,
                            "severity":"high","pattern":r"\bsecret phrase\b"}]}
        r = audit_call({"transcript":"AGENT: secret phrase"}, policy=custom)
        self.assertIn("CUSTOM_RULE", r["finding_codes"])
        self.assertEqual(r["status"], "BLOCK")

if __name__ == "__main__":
    unittest.main()
