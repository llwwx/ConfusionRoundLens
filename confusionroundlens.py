"""Find integer confusion matrices consistent with rounded paper metrics."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "ConfusionRoundLens"
TAGLINE = "Find integer confusion matrices consistent with rounded paper metrics."


def _round_rate(numerator, denominator, scale, mode):
    """Round a nonnegative rational to scaled integer units without binary floats."""
    if not denominator:
        return None
    whole, rem = divmod(numerator * scale, denominator)
    up = 2 * rem > denominator or (2 * rem == denominator and (mode == "half_up" or whole % 2 == 1))
    return whole + int(up)


def analyze(data, base_dir):
    import re

    p = integer(data["positive"], 0, 250000)
    n = integer(data["negative"], 0, 250000)
    d = integer(data["decimals"], 0, 6)
    target = data["reported"]
    scale = 10**d
    if (
        p + n == 0
        or (p + 1) * (n + 1) > 250000
        or not isinstance(target, dict)
        or not target
        or target.keys()
        - {
            "precision",
            "recall",
            "f1",
            "accuracy",
            "specificity",
            "npv",
            "iou",
            "balanced_accuracy",
        }
    ):
        raise ValueError("invalid support or metric set")
    mode = data.get("rounding", "half_up")
    if mode not in ("half_up", "half_even"):
        raise ValueError("rounding must be half_up or half_even")
    expected = {}
    for k, v in target.items():
        if not isinstance(v, str) or not re.fullmatch(
            r"[01]" + (r"\.[0-9]{" + str(d) + "}" if d else ""), v
        ):
            raise ValueError("invalid fixed decimal metric")
        x = int(v.replace(".", ""))
        if x > scale:
            raise ValueError("metric exceeds one")
        expected[k] = x
    count = 0
    lo = {}
    hi = {}
    witnesses = []
    for tp in range(p + 1):
        fn = p - tp
        for fp in range(n + 1):
            tn = n - fp
            parts = {
                "precision": (tp, tp + fp),
                "recall": (tp, p),
                "f1": (2 * tp, 2 * tp + fp + fn),
                "accuracy": (tp + tn, p + n),
                "specificity": (tn, n),
                "npv": (tn, tn + fn),
                "iou": (tp, tp + fp + fn),
                "balanced_accuracy": (tp * n + tn * p, 2 * p * n),
            }
            if any(
                _round_rate(nu, den, scale, mode) != expected[k]
                for k in expected
                for nu, den in [parts[k]]
            ):
                continue
            count += 1
            m = {"tp": tp, "fp": fp, "tn": tn, "fn": fn}
            if len(witnesses) < 10:
                witnesses.append(m)
            for k, v in m.items():
                lo[k] = min(lo.get(k, v), v)
                hi[k] = max(hi.get(k, v), v)
    return report(
        count > 0,
        {"positive": p, "negative": n, "feasible_matrices": count},
        {"examples": witnesses, "minimum": lo, "maximum": hi},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
