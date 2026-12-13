import unittest
from closure6.pipeline import PurchasePipeline
from closure6.factories import create_category_filter, create_price_filter

SAMPLE = [
    {"name": "A", "price": 100, "category": "X"},
    {"name": "B", "price": 200, "category": "Y"},
]

class TestPipeline(unittest.TestCase):
    def test_process(self):
        p = PurchasePipeline([create_category_filter("X")])
        res = p.process(SAMPLE)
        self.assertEqual(len(res), 1)

    def test_len_and_iter(self):
        filters = [create_category_filter("X"), create_price_filter(0, 500)]
        p = PurchasePipeline(filters)
        self.assertEqual(len(p), 2)
        self.assertEqual(list(iter(p)), filters)