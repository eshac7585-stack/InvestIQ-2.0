import unittest
from services import security_engine
from services.security_tools import analyze_message,inspect_domain

class SecurityTests(unittest.TestCase):
    def test_trusted_domain_boundary(self):
        self.assertTrue(security_engine.domain_matches("www.rbi.org.in","rbi.org.in"))
        self.assertFalse(security_engine.domain_matches("rbi.org.in.fake.example","rbi.org.in"))
    def test_invalid_url(self): self.assertFalse(security_engine.analyze_url("")["valid"])
    def test_official_source_directory_loaded(self): self.assertGreater(len(security_engine.OFFICIAL_SOURCES),0)
    def test_message_flags_otp_and_urgency(self):
        result=analyze_message("Your account is blocked. Share OTP immediately", "sms")
        self.assertGreater(result["risk_score"],0); self.assertGreaterEqual(len(result["indicators"]),2)
    def test_empty_message(self): self.assertEqual(analyze_message("")["level"],"NOT ANALYZED")
    def test_domain_input(self): self.assertEqual(inspect_domain("example.com")["domain"],"example.com")

if __name__=="__main__":unittest.main()
