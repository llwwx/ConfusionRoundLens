# ConfusionRoundLens

**Find integer confusion matrices consistent with rounded paper metrics.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Interactive local demo

Open [demo/index.html](demo/index.html) in a browser, edit the examples and analyze locally. Factor IDs in the browser demo must be ASCII.

![Actual browser demo](assets/browser.png)

## Why

Enumerate feasible true positives and false positives given positive/negative support. Use exact integer rational half-up rounding to compare reported precision, recall, F1 and accuracy at a declared decimal precision. Show feasible count range or prove no solution under the protocol.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
confusionroundlens examples/clean.json
confusionroundlens examples/flagged.json --json
```

Or run without installing: `python confusionroundlens.py examples/clean.json`.

## Input contract

positive/negative support integers, product (P+1)*(N+1)<=250000; decimals 0–6; reported metric map with decimal strings in [0,1] and exactly declared decimals. Undefined denominators never match a reported metric. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from confusionroundlens import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
positive: 10
negative: 10
feasible_matrices: 1
exit: 0
```
### Flagged fixture

```text
positive: 10
negative: 10
feasible_matrices: 0
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Binary single-split unweighted metrics only, half-up (not banker's rounding). A feasible matrix is not proof of the paper's actual matrix.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
