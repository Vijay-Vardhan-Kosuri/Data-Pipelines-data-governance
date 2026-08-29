import unittest

from app.governance import govern, tokenize, validate


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.record = {"event_id": "evt-1", "event_type": "customer.updated", "occurred_at": "2026-08-29T00:00:00Z", "customer_id": "customer-1", "consent": True, "email": "person@example.com"}

    def test_valid_record_is_accepted(self):
        result = validate(self.record)
        self.assertTrue(result.accepted)
        self.assertEqual(result.score, 100)
        self.assertIn("pii", result.classifications)

    def test_governance_tokenizes_pii(self):
        governed = govern(self.record)
        self.assertNotEqual(governed["email"], self.record["email"])
        self.assertEqual(governed["email"], tokenize(self.record["email"]))
        self.assertEqual(governed["governance"]["status"], "accepted")

    def test_missing_consent_is_quarantined(self):
        record = dict(self.record, consent=False)
        result = validate(record)
        self.assertFalse(result.accepted)
        self.assertIn("consent_not_granted", result.issues)


if __name__ == "__main__":
    unittest.main()
