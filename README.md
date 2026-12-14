# 子集和包含于四重和集

**截至 2026 年 12 月 14 日，已证 $71\le N\le72$。只剩一个问题，是否存在 72 元可行集？**

[上界 72（6 页 PDF）](proofs/upper72/proof.pdf) · [整数证书与枚举](proofs/upper72/README.md) · [证明顺序](proofs/README.md) · [研究进度](RESEARCH_STATUS.md) · [验证手册](VERIFY.md)

## 问题与进展

设 $A$ 为有限实数集。用 $\Sigma(A)$ 表示全部子集和，含空和 $0$。用 $4A=A+A+A+A$ 表示恰取四项所得的和集，允许重复。若 $\Sigma(A)\subseteq4A$，称 $A$ 可行。求可行集的最大基数 $N$。

**下界 71** 来自下面的对称整数集。

$$
A=([-31,31]\cap\mathbb Z)\cup\lbrace\pm93,\pm155,\pm217,\pm713\rbrace.
$$

其子集和恰为 $-1674$ 到 $1674$ 的全部整数。[区间覆盖证明](proofs/README.md)解释为什么四项就够，[构造证书](baseline/data/construction71.json)列出全部 3,349 个表示。

**上界 72** 来自对一般 73 元情形的排除。[前稿](proofs/size73/proof.pdf)将 986 种排列归约为六个分支。[最新证明](proofs/upper72/proof.pdf)从正负两端同时限制必须出现的和，把六支缩到同一组整数范围。最后留下 845 个完整候选，逐个计算四重和集后，每个都至少漏掉四个必需的子集和。

**若有 72 元解，它必含零且不关于原点对称。** 不含零时加入零仍可行，与上界 72 矛盾。含零的原点对称集有奇数个元素。因此对 $A=-A$，上述构造已达到最大值 71。一般情形的剩余限制见[72 元问题](RESEARCH_STATUS.md)。

## 如何复核

在仓库根目录使用 Python 3.10 或更新版本。以下命令只需标准库，可按需单独运行。

| 目的 | 命令 | 如何读结果 |
| --- | --- | --- |
| 核对 71 元构造与历史回执 | `python verify.py status` | `written_bounds` 为 `[71, 72]`，`identities_checked` 为 `3349`。此命令不重算上界 |
| 复核一般上界的最后一步 | `python verify.py upper72` | `PASS_SIZE73_BOXES` 表示六支归约完成，`PASS_UPPER72_STEP` 表示全部候选已排除 |
| 查阅归约和对称定理 | `python verify.py size73` | 输出交给下一步的六条 `OPEN` 记录，随后核验对称情形 |
| 连同前置证明一起检查 | `python verify.py check` | 重算结构引理、上界 79 至 72 的各步及对称穷举，核对历史回执 |
| 检验自己的候选集 | `python verify.py set -1/2 0 1/2` | `feasible` 表示是否满足原条件，`first_missing` 给出首个漏值 |
| 运行回归测试 | `python verify.py test` | 独立核对末段枚举、报告表格、证书异常与文档链接 |

Windows 可双击 [verify_windows.bat](verify_windows.bat) 做默认检查。含上界 80 及更早有限计算的完整重放使用 `python verify.py replay upper72`。各命令的范围和资源要求见[验证手册](VERIFY.md)。书面归约仍需结合原稿审阅。

## 仓库导航

| 入口 | 内容 |
| --- | --- |
| [上界 72](proofs/upper72/README.md) | [源码](proofs/upper72/proof.tex)、[整数证书核验](proofs/upper72/check.py)、[完整候选枚举](proofs/upper72/finish72.py)与[复算结果](proofs/upper72/result.txt) |
| [73 元归约与对称定理](proofs/size73/README.md) | [八页证明](proofs/size73/proof.pdf)、[六个分支](proofs/size73/result.txt)与[对称穷举](proofs/size73/symmetric.py) |
| [证明目录](proofs/README.md) | 下界构造、历次降界、依赖关系与勘误 |
| [阶段报告](reports/README.md) | [中期报告](reports/2026-12-14/interim.pdf)记录上界为 74 时的进展，后续证明按时间倒序排列 |
| [结构与特例](research/README.md) | 共同整数格、外点整性、延长区间与两个独立等差特例 |
| [回归测试](tests/) | 核验程序的异常测试与独立计数 |

## 从旧版查找文件

[原提交 df85115](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1) 的完整文件树保存在 [baseline/](baseline/)。旧路径前加 `baseline/`，旧命令在该目录内运行。原版记录中的上界 81 和未决根 `(4,142,0)` 反映当时的进度。[上界 80 的衔接说明](proofs/upper80/README.md)列出了后续归约、末根证书和回执。
