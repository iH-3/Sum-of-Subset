# 子集和包含于四重和集

**截至 2026 年 12 月 14 日，已知 $71\le N\le73$，一般情形的精确值仍未知。若 $A=-A$，最大值恰为 71。**

[73 元归约与对称情形（8 页 PDF）](proofs/size73/proof.pdf) · [上界 73（5 页 PDF）](proofs/upper73/proof.pdf) · [最新复算说明](proofs/size73/README.md) · [逐级证明](proofs/README.md) · [研究进度](RESEARCH_STATUS.md) · [验证手册](VERIFY.md)

## 问题与进展

设 $A$ 为有限实数集。用 $\Sigma(A)$ 表示全部子集和，含空和 $0$。用 $4A=A+A+A+A$ 表示恰取四项所得的和集，允许重复。若 $\Sigma(A)\subseteq4A$，称 $A$ 可行。求可行集的最大基数 $N$。

**下界 71** 来自下面的对称整数集。

$$
A=([-31,31]\cap\mathbb Z)\cup\lbrace\pm93,\pm155,\pm217,\pm713\rbrace.
$$

其子集和恰为 $-1674$ 到 $1674$ 的全部整数。[区间覆盖证明](proofs/README.md)解释为什么四项就够，[构造证书](baseline/data/construction71.json)列出全部 3,349 个表示。

**上界 73** 来自对 74 元情形的完整排除。[上界 74 第 5–9 页](proofs/upper74/proof.pdf)从 962 种排列中排除了 959 种。[上界 73 的证明](proofs/upper73/proof.pdf)将余下三种排列按核心正项数分为七支，逐段比较必须覆盖的整数与能落入各段的表示数，七支均得到矛盾。

**关于原点对称时，最大值为 71。** [八页证明](proofs/size73/proof.pdf)排除了所有 73 元对称集。若有 72 元对称解，它必不含零，加入零后就会得到 73 元对称解。上述 71 元构造达到此界。

**一般的 73 元情形还剩六个分支。** 986 种外端排列只余三种，每种的核心正项数只需考虑 27 和 28。任一解经缩放后，子集和必须填满整个整数区间。六个分支都只给出必要条件，详见[各分支的质量上限和下一步](RESEARCH_STATUS.md)。

## 如何复核

在仓库根目录使用 Python 3.10 或更新版本。以下命令只需标准库，可按需单独运行。

| 目的 | 命令 | 如何读结果 |
| --- | --- | --- |
| 核对 71 元构造与历史回执 | `python verify.py status` | `written_bounds` 应为 `[71, 73]`，`identities_checked` 应为 `3349` |
| 复核 73 元归约和对称定理 | `python verify.py size73` | `PASS_SIZE73_REDUCTION` 对应六条未决记录，`PASS_SYMMETRIC71` 表示对称情形已解决 |
| 复核一般上界的最后一步 | `python verify.py upper73` | `PASS_UPPER73_STEP` 表示 74 元的三种排列、七个分支均已排除 |
| 连同前置证明一起检查 | `python verify.py check` | 重算结构引理及上界 79、76、75、74、73 的有限步骤、73 元归约和对称穷举，核对旧回执 |
| 检验自己的候选集 | `python verify.py set -1/2 0 1/2` | `feasible` 表示是否满足原条件，`first_missing` 给出首个漏值 |
| 运行回归测试 | `python verify.py test` | 覆盖证书、报告表格、文档链接和异常处理 |

Windows 可双击 [verify_windows.bat](verify_windows.bat) 做默认检查。含上界 80 及更早有限计算的完整重放使用 `python verify.py replay upper73`。各命令的范围和资源要求见[验证手册](VERIFY.md)。书面归约仍需结合原稿审阅。

## 仓库导航

| 入口 | 内容 |
| --- | --- |
| [阶段报告](reports/README.md) | [中期报告](reports/2026-12-14/interim.pdf)记录上界 74 时的进度，后续[五页证明](proofs/upper73/proof.pdf)排除最后三种排列 |
| [证明目录](proofs/README.md) | 下界构造、历次降界、依赖关系与勘误 |
| [73 元归约与对称定理](proofs/size73/README.md) | [源码](proofs/size73/proof.tex)、[整数证书核验](proofs/size73/check.py)、[对称穷举](proofs/size73/symmetric.py)与[复算表](proofs/size73/result.txt) |
| [上界 73 的验证材料](proofs/upper73/README.md) | [源码](proofs/upper73/proof.tex)、[核验程序](proofs/upper73/check.py)、三份整数证书与[复算结果](proofs/upper73/result.txt) |
| [上界 74 的验证材料](proofs/upper74/README.md) | [源码](proofs/upper74/proof.tex)、[整数证书](proofs/upper74/size75.json)、[核验程序](proofs/upper74/check.py)与[复算结果](proofs/upper74/result.txt) |
| [结构与特例](research/README.md) | 共同整数格、外点整性、延长区间与两个独立等差特例 |
| [回归测试](tests/) | 核验程序的异常测试与独立计数 |

## 从旧版查找文件

[原提交 df85115](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1) 的完整文件树保存在 [baseline/](baseline/)。旧路径前加 `baseline/`，旧命令在该目录内运行。原版记录中的上界 81 和未决根 `(4,142,0)` 反映当时的进度。[上界 80 的衔接说明](proofs/upper80/README.md)列出了后续归约、末根证书和回执。
