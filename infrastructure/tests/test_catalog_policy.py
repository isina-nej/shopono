import importlib.util
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("policy",ROOT/"apps/commerce_platform/commerce_platform/policy.py")
p=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
class CatalogTests(unittest.TestCase):
    def test_metadata_only_draft(self):
        result=p.theme_draft("starter","1.2.3","Theme","Webshop","a"*64)
        self.assertEqual(result["package_id"],"starter@1.2.3")
        self.assertEqual(result["status"],"Draft")
        self.assertNotIn("code_payload",result)
        for engine,checksum in (("Unknown","a"*64),("Webshop","fake")):
            with self.assertRaises(ValueError):
                p.theme_draft("starter","1.2.3","Theme",engine,checksum)
    def test_identity_validation(self):
        self.assertEqual(p.owner_identity("Owner@example.invalid"),"owner@example.invalid")
        for value in ("Administrator","a@b","x@example.invalid\n",None):
            with self.assertRaises(ValueError):
                p.owner_identity(value)
