# 子集和包含于四重和集

给定有限实数集 $A$，记 $V(A)$ 为所有子集和组成的集合，包含空和 $0$。如果每个子集和都能写成四个 $A$ 中元素的和，允许重复，$A$ 最多可以有多少个元素？

$$
V(A)\subseteq A+A+A+A,\qquad \boxed{71\le N\le81}.
$$

这里 $N$ 是最大基数。**精确值未知。** 已有 71 元构造。上界 81 由数学归约和有限证书共同支持。上界 80 仍有两个证明缺口。

| 目的 | 入口 |
| --- | --- |
| 读证明 | [从 71 元例到上界 81](proofs/README.md) · [上界正文 PDF](baseline/reports/upper81_complete_20261021.pdf) · [审查与勘误](proofs/audit.md) |
| 继续研究 | [大小 81 的两个缺口和开放根](RESEARCH_STATUS.md) · [两个长数列特例](research/README.md) |
| 核验结果 | [验证命令与输出含义](VERIFY.md) · [有限证书](baseline/data/upper81_certificates.json.gz) · [上界回执](baseline/results/2026-10-21/upper81/README.md) |

## 一个达到 71 的集合

取 $A=([-31,31]\cap\mathbb Z)\cup\{\pm93,\pm155,\pm217,\pm713\}$。它的子集和恰好是从 $-1674$ 到 $1674$ 的全部整数。[构造证书](baseline/data/construction71.json)给出这 3,349 个整数各自的四项表示。

在仓库根目录运行以下命令，需要 Python 3.10 或更新版本，日常核验只用标准库。

```sh
python verify.py
```

这会逐个核对表示、比对上界 81 的来源和历史回执，再列出大小 81 的未闭合根。输出中 `fresh_upper_bound_arithmetic_replay` 为 `false`。要重放所有有限反证，请显式运行 `python verify.py replay upper81`。

## 目录约定

- [proofs/](proofs/) 串联证明依赖、勘误和补充检查。
- [research/](research/) 按研究问题组织独立文稿、验证器和原始计数。特例不改变一般上界。
- [baseline/](baseline/) 完整保留[原提交 df85115](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1)的目录结构和文件内容，包括历史实验和 26 个旧版 Windows 入口。旧相对路径统一加 `baseline/`，或进入该目录再照原文运行。证书清单使用原相对路径和字节哈希。
- [tests/](tests/) 检查新入口、数据完整性和失败分支。可在根目录运行 `python verify.py test`。
