import importlib.util
from pathlib import Path
import unittest

path=Path(__file__).resolve().parents[1]/"apps/commerce_iran/commerce_iran/money.py"
spec=importlib.util.spec_from_file_location("iran_money",path)
money=importlib.util.module_from_spec(spec)
spec.loader.exec_module(money)

class IranMoneyTests(unittest.TestCase):
    def test_exact_conversion(self):
        self.assertEqual(money.toman_to_rial("۱۲۳"),1230)
        self.assertEqual(money.rial_to_toman(1231),"123.1")
        self.assertEqual(money.toman_to_rial("١٢٣"),1230)
    def test_reject_ambiguous_values(self):
        for value in (True,1.5,-1,"1,000","1.5","1e3","١٢٣ ریال",""):
            with self.subTest(value=value),self.assertRaises(ValueError):
                money.toman_to_rial(value)
    def test_overflow(self):
        with self.assertRaises(ValueError):
            money.toman_to_rial(999_999_999_999_999_999)
