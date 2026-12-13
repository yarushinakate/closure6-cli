import unittest
from closure6.factories import (
    create_discount_applier,
    create_price_filter,
    create_category_filter,
    create_pipeline,
)

SAMPLE = [
    {"name": "Хлеб", "price": 50, "category": "еда"},
    {"name": "Наушники", "price": 2500, "category": "электроника"},
    {"name": "Книга", "price": 600, "category": "книги"},
]

class TestFactories(unittest.TestCase):
    def test_discount(self):
        f = create_discount_applier(10)
        res = f(SAMPLE)
        self.assertEqual(res[0]["price"], 45.0)
        self.assertEqual(res[1]["price"], 2250.0)

    def test_category_filter(self):
        f = create_category_filter("еда")
        res = f(SAMPLE)
        self.assertEqual(len(res), 1)

    def test_price_filter(self):
        f = create_price_filter(100, 1000)
        res = f(SAMPLE)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["name"], "Книга")

    def test_pipeline(self):
        p = create_pipeline([create_category_filter("еда"), create_discount_applier(50)])
        res = p(SAMPLE)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["price"], 25.0)