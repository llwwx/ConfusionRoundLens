import random
import unittest
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from confusionroundlens import analyze


class ConfusionOracle(unittest.TestCase):
    def test_small_random_matrices(self):
        r = random.Random(11)
        for _ in range(60):
            p = r.randrange(1, 10)
            n = r.randrange(1, 10)
            tp = r.randrange(1, p + 1)
            fp = r.randrange(n + 1)

            def fmt(a, b):
                return str(
                    (Decimal(a) / Decimal(b)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                )

            x = {
                "positive": p,
                "negative": n,
                "decimals": 2,
                "reported": {"precision": fmt(tp, tp + fp), "recall": fmt(tp, p)},
            }
            out = analyze(x, Path("."))
            self.assertTrue(out["ok"])
            self.assertIn(
                {"tp": tp, "fp": fp, "tn": n - fp, "fn": p - tp}, out["details"]["examples"]
            )
