import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from confusionroundlens import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"
GOOD = json.loads((ROOT / "clean.json").read_text(encoding="utf-8"))
BAD = json.loads((ROOT / "flagged.json").read_text(encoding="utf-8"))


class AcceptanceTest(unittest.TestCase):
    def test_positive(self):
        self.assertTrue(analyze(GOOD, ROOT)["ok"])

    def test_negative(self):
        self.assertFalse(analyze(BAD, ROOT)["ok"])

    def test_deterministic(self):
        self.assertEqual(analyze(GOOD, ROOT), analyze(GOOD, ROOT))

    def test_cli_positive_negative(self):
        for name, code in [("clean", 0), ("flagged", 1)]:
            with self.subTest(name=name):
                p = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "confusionroundlens",
                        str(ROOT / (name + ".json")),
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(p.returncode, code, p.stderr)
                self.assertEqual(json.loads(p.stdout), analyze(GOOD if code == 0 else BAD, ROOT))

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            p.write_text('{"x":1,"x":2}', encoding="utf-8")
            r = subprocess.run(
                [sys.executable, "-m", "confusionroundlens", str(p), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 2)
            self.assertIn("duplicate JSON key", r.stderr)

    def test_unique(self):
        self.assertEqual(
            analyze(GOOD, ROOT)["details"]["examples"], [{"tp": 8, "fp": 2, "tn": 8, "fn": 2}]
        )

    def test_half_up(self):
        x = {"positive": 3, "negative": 5, "decimals": 2, "reported": {"accuracy": "0.63"}}
        self.assertEqual(analyze(x, ROOT)["summary"]["feasible_matrices"], 4)

    def test_undefined(self):
        x = {"positive": 0, "negative": 3, "decimals": 1, "reported": {"recall": "0.0"}}
        self.assertFalse(analyze(x, ROOT)["ok"])
