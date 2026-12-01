import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("policy", Path(__file__).resolve().parents[1] / "commerce_platform/policy.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)

class PolicyTests(unittest.TestCase):
    def test_site(self):
        self.assertEqual(p.site_for("fashion-2"), "fashion-2.localhost")
        for slug in ("", "platform", "platform-dev", "shop-lab", "../x", "a.b", "A", "-a", "a-", "a"*49, "a\n", None):
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                p.site_for(slug)
    def test_label(self):
        self.assertEqual(p.label("  فروشگاه  "), "فروشگاه")
        for value in ("", "<script>", "x\ny", "a"*121, None):
            with self.assertRaises(ValueError):
                p.label(value)
    def test_lifecycle(self):
        self.assertEqual(p.transition("Requested","Queued","claim"),("Provisioning","Running"))
        self.assertEqual(p.transition("Provisioning","Running","success"),("Provisioned","Succeeded"))
        self.assertEqual(p.transition("Provisioning","Running","fail"),("Failed","Failed"))
        self.assertEqual(p.transition("Failed","Failed","retry"),("Requested","Queued"))
        for state in p.STATES:
            for job in p.JOB_STATES:
                if (state,job)!=("Requested","Queued"):
                    with self.assertRaises(ValueError):
                        p.transition(state,job,"claim")
    def test_evidence(self):
        good = dict.fromkeys(("site_ready","distinct_database","distinct_database_user","required_apps","http_ping"),True)
        self.assertIn("HTTP ping",p.validate_evidence(good))
        for key in good:
            with self.assertRaises(ValueError):
                p.validate_evidence({**good,key:False})
        with self.assertRaises(ValueError):
            p.validate_evidence({**good,"secret":True})

if __name__ == "__main__":
    unittest.main()
