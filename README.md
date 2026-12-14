# 子集和包含于四重和集

**最大基数恰为 71。** 每个达到最大值的集合都含有零，也存在关于原点不对称的极值集。上界采用计算机辅助证明。

[结题报告（16 页 PDF）](reports/final/report.pdf) · [54 份原稿索引与合订方法](reports/final/README.md) · [最后一步（9 页 PDF）](proofs/upper71/proof.pdf) · [整数证书](proofs/upper71/README.md) · [验证手册](VERIFY.md)

首次阅读可从结题报告第 2 页的构造入手。第 3–8 页说明为何要逐级排除，第 9–12 页给出最后四支的归约与矛盾，第 13–16 页列出极值集分类的范围、核验方法和旧稿勘误。

## 问题

设 $A$ 为有限实数集，$\Sigma(A)$ 为所有子集的元素和组成的集合，包含空和 $0$。记 $4A=A+A+A+A$，四项可重复选取。若 $\Sigma(A)\subseteq 4A$，称 $A$ 可行。求可行集的最大基数 $N$。

## 怎样达到 71

令

$$
B=([-31,31]\cap\mathbb Z)\cup\lbrace\pm93,\pm155,\pm217\rbrace,\qquad
A=B\cup\lbrace p,-q\rbrace.
$$

**$p,q$ 各自任选 713 或 714。** 例如取 $p=714,q=713$ 就得到一个不对称的 71 元集。下表给出覆盖正半段所需的三个整数区间。负半段对 $q$ 同理。

| 四项的取法 | 至少覆盖的整数区间 |
| --- | --- |
| 四项都在 $B$ 中 | $[0,682]$ |
| 一项取 $p$，另三项在 $B$ 中 | $[p-465,p+465]$ |
| 两项取 $p$，另两项在 $B$ 中 | $[2p-248,2p+248]$ |

这三段相接，覆盖到正项之和 $p+961$。当 $p=q=713$ 时，[逐值证书](baseline/data/construction71.json)列出全部 3,349 个子集和的表示。[证明第 9 页](proofs/upper71/proof.pdf)进一步证明，**含上述 $B$** 的 71 元可行集恰有这四个。一般极值集的分类不在此结论内。

## 为什么不能有 72 个点

1. [历次降界](proofs/README.md)已排除 73 元及以上的集合。这里需要逐级证明，任意删点可能破坏原有的四项表示。
2. [72 元归约](proofs/size72/proof.pdf)把 986 种排列缩减到四个分支。任一假想解都含零，正负项数为 35 和 36。归一化后，子集和填满从负项和到正项和的整数区间。
3. [最后一步](proofs/upper71/proof.pdf)同时考虑正负两端对同一整数的表示要求。四份整数证书直接排除 55 个子分支，余下三组范围都要求两个相邻开区间同时被覆盖。第二段取等时只容许一个重叠点，第一段却迫使一个缺失的数属于原集合，矛盾。

于是 $N=71$。若 71 元可行集不含零，添零不改变子集和，四重和集只能增大，便会得到 72 元可行集。故每个极值集都含零。

## 如何复核

在仓库根目录使用 Python 3.10 或更新版本。下列命令只需标准库。

| 命令 | 用途 |
| --- | --- |
| `python verify.py status` | 核对原构造与历史回执，显示 `written_bounds` 为 `[71, 71]`。不重算上界 |
| `python verify.py upper71` | 重建四支并比对[最后一步复算表](proofs/upper71/result.txt)，末行为 `PASS_UPPER71_STEP` |
| `python verify.py check` | 复算结构引理、上界 79 至 71 各步的新增算术及对称穷举，核对历史回执 |
| `python verify.py test` | 检查证书异常、独立枚举、端点构造、报告表格和文档链接 |
| `python verify.py set -1/2 0 1/2` | 直接检验自己的有理数集，若不满足条件则给出首个漏值 |

Windows 可双击 [verify_windows.bat](verify_windows.bat) 运行默认检查。`python verify.py replay upper71` 还会重放上界 80 及更早的有限计算。计算程序核对整数证书与枚举，书面归约须结合各篇原稿审阅。详见[验证手册](VERIFY.md)。

## 仓库导航

- [结题报告与原稿索引](reports/final/README.md)按证明顺序列出采用稿、独立特例及历史版本，附 [XeLaTeX 源码](reports/final/report.tex)和[目录清单](reports/final/catalogue.csv)。
- [证明与依赖](proofs/README.md)按上界顺序连接原稿、复算表和勘误。最后两步分别排除 [73 元](proofs/upper72/README.md)与 [72 元](proofs/upper71/README.md)。
- [研究结论](RESEARCH_STATUS.md)列出最后三次降界各分支的去向。[阶段报告](reports/README.md)保留各阶段的结论与日期。
- [结构与特例](research/README.md)收录共同整数格、外点整性、延长区间与两个独立等差特例。
- [回归测试](tests/)含[最后一步的独立检查](tests/test_upper71.py)。

## 从旧版查找文件

[原提交 df85115](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1) 的完整文件树保存在 [baseline/](baseline/)。旧路径前加 `baseline/`，旧命令在该目录内运行。原版记录中的上界 81 和未决根 `(4,142,0)` 反映当时的进度。[上界 80 的衔接说明](proofs/upper80/README.md)列出了后续归约、末根证书和回执。
