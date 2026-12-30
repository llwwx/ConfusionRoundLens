<div align="center">

<img src="assets/banner.zh-CN.svg" alt="ConfusionRoundLens · 保留一位小数时，四分之一按不同规则可写成 0.2 或 0.3" width="100%">

**给定正负样本数，核验舍入后的二分类指标是否能由同一张整数混淆矩阵得到。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/ConfusionRoundLens/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

怀疑结果表有误时，先确认作者遇到正好居中的数值如何舍入。**一位小数**就可能改变可行混淆矩阵的数量。

[查看英文桌面截图](assets/browser.png)

## 一分钟上手 · 舍入规则会改变可行性

正样本共 4 个，召回率 1/4 恰好等于 0.25。保留一位小数时，`"rounding":"half_even"` 得到 `"0.2"`，默认 `half_up` 得到 `"0.3"`。可在[演示](demo/index.html) 中选择 **Half-even ties**。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python confusionroundlens.py examples/half_even.json --json
```

[完整输入](examples/half_even.json) · [完整报告](examples/half_even.report.json) · 退出码 `0` · `details.examples`

```json
[{"tp": 1, "fp": 1, "tn": 3, "fn": 3}]
```

`reported` 中填写固定小数位的字符串。新增 `specificity`（TN / 负样本数）、`npv`（TN / 预测为负的样本数）、`iou`（TP / (TP + FP + FN)）和 `balanced_accuracy`（未舍入的召回率与特异度的平均值）。所要求的任一指标无定义时排除该候选。舍入模式对全部指标生效，枚举上限仍为 250000 个矩阵。

<img src="assets/demo.zh-CN.svg" alt="half_even.json 的终端结果及退出码 0" width="100%">

## 为什么用 ConfusionRoundLens

- 舍入后的 F1 与召回率矛盾。
- 样本量太小，部分指标值不可能出现。
- 零分母导致指标无定义。

<img src="assets/concept.zh-CN.svg" alt="保留一位小数时，四分之一按不同规则可写成 0.2 或 0.3" width="100%">

这张矩阵的 TP 为 1，FN 为 3。**五成双**让召回率 `1/4` 与报告中的 `0.2` 相符。网页切换到**五入**后，同一组指标无解。

## 快速开始

[观看中文演示](assets/walkthrough.zh-CN.mp4) · 13.5 秒，无声，中文字幕。

下载仓库后，在浏览器中打开 [demo/index.html](demo/index.html)，可选择内置样例或直接修改输入。

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python confusionroundlens.py examples/clean.json
python -m pip install .
confusionroundlens examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
confusionroundlens examples/flagged.json
```

## 工作原理

按正负样本数枚举真阳性和假阳性计数。逐项用精确整数运算和选定的舍入规则核对指标。分母为零的指标无法匹配报告值。结果给出可行矩阵数量、各计数的范围与最多十个示例。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "positive": 10,
  "negative": 10,
  "feasible_matrices": 0
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
confusionroundlens examples/clean.json --json > report.json
```

## 输入与输出

`positive` 和 `negative` 为非负整数，和必须大于零，且 `(positive + 1) × (negative + 1) ≤ 250000`。`decimals` 取 0 至 6。`reported` 至少提供 `precision`、`recall`、`f1`、`accuracy`、`specificity`、`npv`、`iou` 或 `balanced_accuracy` 中的一项。各值均须为 [0, 1] 范围内的数字字符串，小数位数与声明严格一致。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `positive` | `10` | `10` |
| `negative` | `10` | `10` |
| `decimals` | `2` | `2` |
| `reported` | 对象 (4) | 对象 (3) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `positive` | `10` | `10` |
| `negative` | `10` | `10` |
| `feasible_matrices` | `1` | `0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
confusionroundlens [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

仅适用于单次划分、未加权的二分类指标。请让 `rounding` 与原报告一致，选择 `half_up`（默认，逢半进位）或 `half_even`（逢半取偶）。可行解不能证明原始观测记录就是如此。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
