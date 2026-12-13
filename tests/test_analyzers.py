import unittest
from closure6.analyzers import PurchaseAnalyzer
from closure6.factories import create_discount_applier

SAMPLE = [{"name": "X", "price": 100, "category": "еда"}]

class TestAnalyzer(unittest.TestCase):
    def test_call_and_history(self):
        a = PurchaseAnalyzer(SAMPLE)
        a(create_discount_applier(10))
        self.assertEqual(a.data[0]["price"], 90.0)
        self.assertGreaterEqual(len(a.history()), 1)

    def test_len_and_str(self):
        a = PurchaseAnalyzer(SAMPLE)
        self.assertEqual(len(a), 1)
        self.assertIn("PurchaseAnalyzer", str(a))