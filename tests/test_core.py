import os, unittest
from datetime import date
from pqc_deadlines.core import load_policies, applicable, assess, read_systems
EX = os.path.join(os.path.dirname(__file__), "..", "examples", "inventory.csv")


class T(unittest.TestCase):
    def setUp(self):
        self.p = load_policies()
        self.rows = {r["system"]: r for r in assess(read_systems(EX), self.p, date(2026, 12, 6))}

    def test_firmware_misses_cnsa(self):
        r = self.rows["firmware-signer"]
        self.assertEqual(r["status"], "plan-misses-deadline")
        self.assertEqual(r["deadline"]["date"], "2030-12-31")

    def test_high_priority_uses_earliest(self):
        r = self.rows["public-website"]
        self.assertEqual(r["deadline"]["date"], "2030-12-31")   # EU high-risk by 2030
        self.assertEqual(r["status"], "on-track")

    def test_no_plan(self):
        self.assertEqual(self.rows["core-vpn"]["status"], "no-plan")

    def test_nist_small_keys(self):
        ms = applicable({"algorithms": "RSA-2048", "jurisdictions": "us-federal"}, self.p)
        self.assertIn(("deprecated", "2030-12-31"), [(m["milestone"], m["date"]) for m in ms])
        self.assertEqual(self.rows["hr-portal"]["status"], "on-track")

    def test_pq_compliant(self):
        self.assertEqual(self.rows["new-api"]["status"], "compliant")

    def test_ordering(self):
        rows = assess(read_systems(EX), self.p, date(2026, 12, 6))
        self.assertEqual(rows[0]["status"], "plan-misses-deadline")


if __name__ == "__main__":
    unittest.main()
