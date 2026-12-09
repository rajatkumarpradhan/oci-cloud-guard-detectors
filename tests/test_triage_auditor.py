import json
import unittest

from audit import triage_auditor as auditor

GOOD = {
    "target": {"scope": "COMPARTMENT", "covers_subtree": True},
    "detector_rules": [
        {"name": "open-security-group", "risk": "HIGH", "enabled": True},
        {"name": "public-bucket", "risk": "CRITICAL", "enabled": True},
        {"name": "idle-load-balancer", "risk": "LOW", "enabled": False},
    ],
    "responder_rules": [
        {"name": "open-security-group", "risk": "HIGH", "enabled": True},
        {"name": "public-bucket", "risk": "CRITICAL", "enabled": True},
    ],
    "silenced": [],
}


def good():
    return json.loads(json.dumps(GOOD))


class TestHandle(unittest.TestCase):
    def test_invalid_json(self):
        self.assertEqual(auditor.handle("{nope")["error"], "invalid JSON")

    def test_non_object(self):
        self.assertEqual(auditor.handle("[1]")["error"], "document must be a JSON object")

    def test_good_passes(self):
        out = auditor.handle(json.dumps(GOOD))
        self.assertTrue(out["ok"])
        self.assertEqual(out["verdict"], "pass")
        self.assertEqual(out["findings"], [])


class TestTarget(unittest.TestCase):
    def test_bad_scope(self):
        c = good()
        c["target"]["scope"] = "REGION"
        self.assertTrue(any("scope" in f for f in auditor.audit_config(c)))

    def test_single_compartment(self):
        c = good()
        c["target"]["covers_subtree"] = False
        self.assertTrue(any("subtree" in f for f in auditor.audit_config(c)))


class TestDetectors(unittest.TestCase):
    def test_empty_detectors(self):
        c = good()
        c["detector_rules"] = []
        self.assertIn("detector_rules must be a non-empty JSON array", auditor.audit_config(c))

    def test_high_risk_disabled(self):
        c = good()
        c["detector_rules"][0]["enabled"] = False
        self.assertTrue(any("must stay enabled" in f for f in auditor.audit_config(c)))

    def test_unknown_risk(self):
        c = good()
        c["detector_rules"][0]["risk"] = "SEVERE"
        self.assertTrue(any("unknown risk" in f for f in auditor.audit_config(c)))


class TestRespondersAndSilencing(unittest.TestCase):
    def test_missing_responder(self):
        c = good()
        c["responder_rules"] = c["responder_rules"][:1]
        self.assertTrue(any("no responder rule" in f for f in auditor.audit_config(c)))

    def test_responder_disabled(self):
        c = good()
        c["responder_rules"][0]["enabled"] = False
        self.assertTrue(any("must be enabled" in f for f in auditor.audit_config(c)))

    def test_silenced_without_expiry(self):
        c = good()
        c["silenced"] = [{"problem": "public-bucket"}]
        self.assertTrue(any("expiry" in f for f in auditor.audit_config(c)))

    def test_silenced_with_expiry(self):
        c = good()
        c["silenced"] = [{"problem": "idle-load-balancer", "expires": "2027-01-31"}]
        self.assertEqual(auditor.audit_config(c), [])


if __name__ == "__main__":
    unittest.main()
