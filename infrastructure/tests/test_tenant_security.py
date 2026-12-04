import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
import json
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("security_probe",ROOT/"scripts/tenant-security.py")
s=importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
class SecurityProbeTests(unittest.TestCase):
    def test_write_probe_shape(self):
        compile(s.WRITE_PROBE,"<probe>","exec")
        self.assertIn("WHERE 1=0",s.WRITE_PROBE)
        self.assertIn("conn.rollback()",s.WRITE_PROBE)
        self.assertIn("deny(a,b)",s.WRITE_PROBE)
        self.assertIn("deny(b,a)",s.WRITE_PROBE)
    def test_write_evidence_fail_closed(self):
        with patch.object(s.p,"compose",return_value=SimpleNamespace(stdout="{}")):
            with self.assertRaises(RuntimeError):
                s.write_check(ROOT,["a","b"])
    def test_session_denial_requires_correct_status(self):
        with patch.object(s,"request",return_value=(403,b"",[])):
            self.assertIsNone(s.logged_user("a","sid=private"))
        with patch.object(s,"request",return_value=(500,b"",[])):
            with self.assertRaises(RuntimeError):
                s.logged_user("a","sid=private")
    def test_login_rejects_admin(self):
        with patch.object(s,"request") as req:
            with self.assertRaises(RuntimeError):
                s.login("a","Administrator","private")
            req.assert_not_called()
