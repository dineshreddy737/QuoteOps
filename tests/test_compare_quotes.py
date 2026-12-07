import copy
import json
import unittest
from decimal import Decimal
from pathlib import Path

from compare_quotes import compare_quotes

DATA = json.loads((Path(__file__).resolve().parents[1] / "data" / "sample_quotes.json").read_text(encoding="utf-8"))


class CompareQuotesTests(unittest.TestCase):
    def setUp(self):
        self.request = copy.deepcopy(DATA["request"])
        self.quotes = copy.deepcopy(DATA["quotes"])

    def test_example_and_missing_bag_weight(self):
        result = compare_quotes(self.request, self.quotes)
        self.assertEqual([r["total"] for r in result["ranking"]], [Decimal("12800"), Decimal("12900")])
        self.assertEqual(result["recommended_suppliers"], ["Supplier A"])
        self.assertTrue(result["review_required"])
        self.assertEqual(result["results"][2]["status"], "needs_review")
        self.assertIn("bag weight", result["results"][2]["reason"])

    def test_late_quote_is_not_ranked(self):
        self.quotes[0]["delivery_days"] = 8
        result = compare_quotes(self.request, self.quotes)
        self.assertEqual(result["recommended_suppliers"], ["Supplier B"])
        self.assertIn("deadline", result["results"][0]["reason"])

    def test_missing_shipping_and_wrong_quantity_require_review(self):
        self.quotes[0]["shipping"] = None
        self.quotes[1]["quantity"] = "9"
        result = compare_quotes(self.request, self.quotes)
        self.assertEqual(result["ranking"], [])
        self.assertEqual(result["recommended_suppliers"], [])

    def test_equal_costs_are_tied(self):
        self.quotes[1]["shipping"] = "1300"
        result = compare_quotes(self.request, self.quotes[:2])
        self.assertEqual(result["recommended_suppliers"], ["Supplier A", "Supplier B"])

    def test_invalid_nonfinite_and_fractional_bags(self):
        self.quotes[0]["price"] = "NaN"
        self.quotes[1]["quantity"] = "10.5"
        result = compare_quotes(self.request, self.quotes[:2])
        self.assertEqual(len(result["ranking"]), 0)


if __name__ == "__main__":
    unittest.main()
