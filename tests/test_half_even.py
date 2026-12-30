"""Regressions for half even."""

import json
import unittest
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from pathlib import Path

from confusionroundlens import _round_rate, analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="half_even"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class HalfEvenTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("half_even.report"))
        self.assertEqual(data, example())

    def test_even_rounding_changes_feasibility(self):
        got = analyze(example(), ROOT)
        self.assertEqual(got["details"]["examples"], [{"tp": 1, "fp": 1, "tn": 3, "fn": 3}])
        self.assertFalse(analyze(dict(example(), rounding="half_up"), ROOT)["ok"])

    def test_rounding_against_decimal_oracle(self):
        for mode, rule in (("half_even", ROUND_HALF_EVEN), ("half_up", ROUND_HALF_UP)):
            for n in range(1, 10):
                for digits in (0, 1, 2):
                    for k in range(n + 1):
                        value = Decimal(k) / Decimal(n)
                        expected = value.quantize(Decimal(1).scaleb(-digits), rounding=rule)
                        self.assertEqual(
                            _round_rate(k, n, 10**digits, mode), int(expected * 10**digits)
                        )

    def test_undefined_rates_are_not_zeros(self):
        for metric in ["specificity", "balanced_accuracy"]:
            data = dict(example(), negative=0, reported={metric: "0.0"})
            self.assertFalse(analyze(data, ROOT)["ok"])
        self.assertIsNone(_round_rate(0, 0, 10, "half_even"))

    def test_metric_names_and_rounding_mode_are_strict(self):
        for extra in [
            {"rounding": "bankers"},
            {"rounding": None},
            {"reported": {"iou": 0.5}},
            {"reported": {"specificity": "0.50"}},
        ]:
            with self.assertRaises(ValueError):
                analyze({**example(), **extra}, ROOT)
