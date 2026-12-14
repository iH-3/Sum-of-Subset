# 子集和包含于四重和集

设 $A$ 为有限实数集，$\Sigma(A)$ 为所有子集和组成的集合，包括空和。若每个子集和都能写成四个 $A$ 中元素的和，允许重复，最大基数 $N$ 是多少？

$$
\Sigma(A)\subseteq A+A+A+A,\qquad \boxed{71\le N\le74}.
$$

**[中期研究报告（PDF，6 页）](reports/2026-12-14/interim.pdf)**　[报告目录与源码](reports/README.md) · [完整证明顺序](proofs/README.md) · [待解决的问题](RESEARCH_STATUS.md) · [验证手册](VERIFY.md)

## 已知结论

- **下界 71**　取 $A=([-31,31]\cap\mathbb Z)\cup\{\pm93,\pm155,\pm217,\pm713\}$。其子集和恰为从 $-1674$ 到 $1674$ 的全部整数。[构造证书](baseline/data/construction71.json)给出全部 3,349 个四项表示。
- **上界 74**　[最新证明](proofs/upper74/proof.pdf)第 1–4 页排除了 75 元的最后三个分支。[整数证书索引](proofs/upper74/README.md)给出核验入口与前置条件。
- **精确值未知**　74 元的 962 种排列中已排除 959 种。余下三种都要求归一化后的子集和填满整个整数区间。[研究进度](RESEARCH_STATUS.md)列出各支的核心范围与尚待检验的十六个点。

## 仓库导航

| 目录 | 用途 |
| --- | --- |
| [reports/](reports/README.md) | 按日期归档阶段报告，标明报告所据的提交 |
| [proofs/](proofs/README.md) | 构造、逐级上界、勘误、源稿及对应证书 |
| [research/](research/README.md) | 一般结构引理、外点整性、延长区间与两个独立特例 |
| [tests/](tests/) | 核对文稿表格、证书错误处理和命令入口 |
| [baseline/](baseline/) | [原提交 df85115](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1)的完整文件树。旧路径前加 `baseline/`，旧命令在该目录内运行 |

## 快速复核

从仓库根目录使用 Python 3.10+ 标准库。以下命令按所需范围选用。

| 命令 | 范围 |
| --- | --- |
| `python verify.py status` | 核对下界构造和历史回执 |
| `python verify.py upper74` | 复核 75 元排除和 74 元归约 |
| `python verify.py check` | 另含前置结构、上界 79、76、75 的计算及仓库数据检查 |
| `python verify.py test` | 运行回归测试 |

包含历史有限计算的长重放用 `python verify.py replay upper74`。书面归约的适用条件仍需对照[原稿](proofs/README.md)审阅。
