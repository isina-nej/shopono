import importlib.util
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("policy",ROOT/"apps/commerce_platform/commerce_platform/policy.py")
p=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
class PlanTests(unittest.TestCase):
    def test_draft_only(self):
        row=p.draft_plan("starter"," Starter ",150000,"Monthly",100,500)
        self.assertEqual(row["status"],"Draft")
        self.assertEqual(row["price_irr"],150000)
        self.assertEqual(row["display_name"],"Starter")
    def test_invalid_prices_and_limits(self):
        for price in (-1,True,1.5,10**13):
            with self.assertRaises(ValueError):
                p.draft_plan("starter","Starter",price,"Monthly",100,500)
        with self.assertRaises(ValueError):
            p.draft_plan("starter","Starter",100,"Weekly",100,500)
        with self.assertRaises(ValueError):
            p.draft_plan("starter","Starter",100,"Monthly",0,500)
