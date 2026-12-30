<div align="center">

<img src="assets/banner.svg" alt="ConfusionRoundLens · Find integer confusion matrices consistent with rounded paper metrics." width="100%">

**Find integer confusion matrices consistent with rounded paper metrics.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ConfusionRoundLens/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

## One minute · A different rounding rule changes feasibility

With four positives, recall 1/4 is exactly 0.25. Reporting one decimal gives `"0.2"` under `"rounding":"half_even"` but `"0.3"` under the default `half_up`. Try **Half-even ties** in the [demo](demo/index.html).

Run from the checkout with Python 3.11+. No install needed.

```bash
python confusionroundlens.py examples/half_even.json --json
```

[Input](examples/half_even.json) · [Full report](examples/half_even.report.json) · Exit `0` · `details.examples`

```json
[{"tp": 1, "fp": 1, "tn": 3, "fn": 3}]
```

Provide fixed-decimal strings in `reported`. Supported additions are `specificity` (TN / negatives), `npv` (TN / predicted negatives), `iou` (TP / (TP + FP + FN)) and `balanced_accuracy` (the mean of unrounded recall and specificity). Undefined requested rates eliminate a candidate. The rounding mode applies to every reported metric. The enumeration limit remains 250000 matrices.

## Why ConfusionRoundLens?

- Rounded F1 conflicts with recall.
- Small supports make some rates impossible.
- A zero denominator hides an undefined metric.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · feasible_matrices" width="100%">

## Quick start

[Watch the walkthrough](assets/walkthrough.mp4) · 13.5 seconds, silent with English captions.

Open [demo/index.html](demo/index.html) locally in your browser. Select either fixture or edit the input.

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python confusionroundlens.py examples/clean.json
python -m pip install .
confusionroundlens examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
confusionroundlens examples/flagged.json
```

<img src="assets/demo.svg" alt="ConfusionRoundLens terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Enumerate true-positive and false-positive counts consistent with the supports. Compare each reported rate using exact integer arithmetic and the selected rounding rule. An undefined denominator cannot match a reported rate. The result gives the number of feasible matrices, count ranges and up to ten examples.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from confusionroundlens import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["reported"]["f1"] = "0.95"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "positive": 10,
  "negative": 10,
  "feasible_matrices": 0
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
confusionroundlens examples/clean.json --json > report.json
```

## Input and output

`positive` and `negative` are nonnegative integers with a positive sum and `(positive + 1) × (negative + 1) ≤ 250000`. Set `decimals` from 0 to 6. In `reported`, supply at least one of `precision`, `recall`, `f1`, `accuracy`, `specificity`, `npv`, `iou` or `balanced_accuracy`. Each value must be a string in [0, 1] with exactly that many decimal places.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `positive` | `10` | `10` |
| `negative` | `10` | `10` |
| `decimals` | `2` | `2` |
| `reported` | object (4) | object (3) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `positive` | `10` | `10` |
| `negative` | `10` | `10` |
| `feasible_matrices` | `1` | `0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
confusionroundlens [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Use unweighted binary metrics from a single split. Match the original `rounding` convention, either `half_up` (default) or `half_even`. Feasibility alone cannot identify the original observations.

## Development

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
