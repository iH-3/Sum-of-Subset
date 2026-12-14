# 证明与依赖

[首页](../README.md) · [结题报告](../reports/final/report.pdf) · [原稿索引](../reports/final/README.md) · [阶段报告](../reports/README.md) · [原快照审查](audit.md) · [核验命令](../VERIFY.md) · [研究结论](../RESEARCH_STATUS.md)

## 怎样读这条证明

最大基数 **$N=71$**。下界可直接用下节的三个区间核对。上界需要逐级排除，因为任意删点可能破坏四项表示。每次已知 $N\le n$ 时，若存在 $n$ 元解则它必含零，否则加入零就得到 $n+1$ 元解。

| 已知上界 | 本步排除的基数 | 证明与计算依据 | 后续要用的结果 |
| ---: | --- | --- | --- |
| 81 | 81 | [一般归约](upper80/general.pdf) · [有限覆盖](upper80/README.md) | 得到 $N\le80$，旧根 `(4,142,0)` 已排除 |
| 80 | 80 | [共同单位与半径](../research/lattice/README.md) · [外点整性](../research/lattice/outer.md) · [延长区间](../research/coverage/README.md) · [上界 79](upper79/README.md) | 79 元余五种排列 |
| 79 | 79、78、77 | [上界 76](upper76/README.md) · [复算表](upper76/result.txt) | 得到 $N\le76$ |
| 76 | 76 | [上界 75](upper75/README.md) · [复算表](upper75/result.txt) | 75 元余两种排列，细分为三个位置分支 |
| 75 | 75 | [上界 74](upper74/README.md) · [复算表](upper74/result.txt) | 74 元余三种必要排列 |
| 74 | 74 | [上界 73](upper73/README.md) · [复算表](upper73/result.txt) | 排除三种排列，得到 $N\le73$ |
| 73 | 73 | [73 元归约](size73/README.md) · [上界 72](upper72/README.md) · [复算表](upper72/result.txt) | 六支均排除，得到 $N\le72$ |
| 72 | 72 | [四支归约](size72/README.md) · [排除 72 元](upper71/README.md) · [复算表](upper71/result.txt) | 排除四支，得到 $N=71$ |

[对称情形的独立证明](size73/proof.pdf)第 7 至 8 页给出原点对称时最大值 71。一般定理不要求对称。含指定 69 点的极值集见[最后一稿第 9 页](upper71/proof.pdf)。

## 71 元下界

令 $C=[-31,31]\cap\mathbb Z$，$B=C\cup\{\pm93,\pm155,\pm217\}$，$A=B\cup\{\pm713\}$。正元素的和为 $496+93+155+217+713=1674$。从 1 开始，每个新正数不超过此前的和加一，故正侧子集和连续，负侧由对称性得到。

在四项和一侧，$2C$ 和六个 $C$ 的平移使 $2B$ 覆盖半径 248 的整数区间。逐次加 $0,\pm217$，得到 $3B$ 和 $4B$ 分别覆盖半径 465 和 682 的整数区间。于是下列三段覆盖全部非负目标，负侧同理。

| 四项的来源 | 保证覆盖的整数 |
| --- | --- |
| $4B$ | $[0,682]$ |
| $713+3B$ | $[248,1178]$ |
| $1426+2B$ | $[1178,1674]$ |

[原始构造及初等上界](../baseline/reports/research_report.pdf) · [源稿](../baseline/reports/research_report.tex) · [逐项证书](../baseline/data/construction71.json)

## 从 72 到 71

[七页证明](size72/proof.pdf)以一般上界 72 为前提。运行 `python verify.py size72` 复算[证书与分支清单](size72/README.md)。四条 `OPEN` 记录是下一步的输入。

| 页 | 检查重点 |
| --- | --- |
| 1 | 正负点数为 35 和 36，子集和填满整数区间。由核心质量推出必有的二和 |
| 2–4 | 前缀的最后标记，第 55 步首次越过时的五点删法，缺口代价与边界 |
| 5–6 | 从 986 种排列到六种次序。分离两个极点，允许缺口时再做两端计数 |
| 7 | 核心秩、最大值的分支覆盖，2,304 次直接检查和交给下一步的四支 |

接着读[最大基数为 71](upper71/proof.pdf)。运行 `python verify.py upper71` 核对[四份证书与末段枚举](upper71/README.md)。

| 页 | 检查重点 |
| --- | --- |
| 1–2 | 构造与四支的共同前提。使用归约产生的完整不等式组 |
| 3–4 | 先证 $L_v\ge3c_v$，再用本侧表示限制对侧附加来源的有效范围 |
| 5 | 逐支核对 2,773 条计数不等式和分组覆盖，导出 55 个反证和三组参数界 |
| 6–7 | 两个相邻开区间的覆盖相互矛盾，排除三组。由添零得极值集必含零 |
| 8 | 复核范围和独立枚举。无需枚举整个集合 |
| 9 | 固定下界构造中的 $B$，分类所有补入两点的方案。此项独立于上界 |

## 从 73 到 72

先读[73 元归约](size73/proof.pdf)第 1 至 7 页，核对从 986 种排列到六个分支的步骤。运行 `python verify.py size73`，六条 `OPEN` 是交给[上界 72](upper72/proof.pdf)的输入。再运行 `python verify.py upper72`，核对[证书和枚举](upper72/README.md)。

| 页 | 检查重点 |
| --- | --- |
| 1–2 | 由两端目标 $2L_v+x$ 和 $2L_o-x$ 得到三种覆盖条件，核对例外值和第四个平移 |
| 3–4 | 逐条检查截点与候选清单。将秩为 28 的分支按最大绝对值细分，异码时保留两个方向 |
| 5–6 | 证明极点差值属于 $D+D$，配对正负两侧并核对 845 个集合。另见[独立核对](../tests/test_upper72.py) |

## 从 74 到 73

[上界 73](upper73/proof.pdf)重建前稿剩下的三种排列。两侧同码时利用反射，异码时保留所有方向。七个分支分别用正整数权重推出矛盾。运行 `python verify.py upper73` 核对[整数证书](upper73/README.md)。

| 页 | 检查重点 |
| --- | --- |
| 1–2 | 为什么每个新窗口都是目标，改变左端时如何重新列出固定值 |
| 3 | 两个截点之间的容量，截在普通中心时如何利用正负项数 |
| 4 | 中央区间的合并计数和第一条不等式的 54 个候选 |
| 5 | 三份证书共 364 条新不等式、七个正的矛盾常数 |

## 从 75 到 74

[上界 74](upper74/proof.pdf)承接下节的三个位置分支。运行 `python verify.py upper74` 核对[整数证书与新目录](upper74/README.md)。

| 页 | 目标 | 核查重点 |
| --- | --- | --- |
| 1–4 | 排除 75 元 | 分别从窗口两端计数。前两支逐项验证例外值，第三支累计分配数，最后得到常数为 1、2、70 的整数反证 |
| 5–7 | 重建 74 元的缺口与间距界 | $P=10$ 的需求至少 163，容量至多 118。$P=13$ 允许编号 4 保留 |
| 8–9 | 归约 74 元 | 核验 962 种排列及其中七种的 423 种位置。仅余三支，均要求子集和为满区间 |

## 从 76 到 75

[上界 75](upper75/proof.pdf)承接下节。运行 `python verify.py upper75` 复核[本稿计算](upper75/README.md)。参数 $P$ 按凸包是否相交计数。

| 页 | 目标 | 核查重点 |
| --- | --- | --- |
| 1–6 | 控制 76、75 元的缺口，排除 $P=10,11$ | 含奇数的稠密前缀与最后一次标记。75 元若只有一个长尾，下界 1292 比上限大 1 |
| 7–9 | 排除 76 元 | 不预设首项命中。最后一支的六对标签均互斥，容量至多 54，需求至少 56 |
| 10–11 | 归约 75 元 | 470 种余下两种。对它们的 72 种插法分别核对，只余三种，均要求子集和填满整个整数区间 |

## 从 79 到 76

[上界 76](upper76/proof.pdf)按基数从大到小处理。各步都使用下一节的整数格和覆盖计数。运行 `python verify.py upper76` 可重建并核验[新增计算](upper76/README.md)。

| 页 | 目标 | 关键步骤 |
| --- | --- | --- |
| 1–5 | 排除 79 元 | 估计核心交叠，单侧或双侧延长目标区间，补齐前稿五种排列的排除 |
| 6–12 | 排除 78 元 | 用前缀控制缺口，分别验证正目标、开窗前提和延长后的分配 |
| 13–15 | 排除 77 元 | 删去长尾后保留对角和节省，允许第四中心保留，逐个截取连续块 |

## 从 80 到 79

[上界 79](upper79/proof.pdf)承接下一节的上界 80。加零保持可行，所以 80 元反例必含零。按以下顺序核对。

| 顺序 | 内容 | 验证入口 |
| --- | --- | --- |
| 1 | [共同单位](../research/lattice/README.md)及[外点整性](../research/lattice/outer.md)把实数集归一化到共同整数格，并在 80 元时排除 $p\le11$ | `python verify.py lattice` 和 `python verify.py outer` |
| 2 | [延长区间](../research/coverage/README.md)排除 80 元的 $p=12,13,14$ | `python verify.py coverage` |
| 3 | [最后四个计数](upper79/README.md)用稠密前缀和凸包计数排除 $P\ge15$。因 $P\ge p$，80 元解不存在 | `python verify.py upper79` |

[上界 79 第 8 至 11 页](upper79/proof.tex)继续研究 79 元，得到[五种必要排列](upper79/low.json)，作为上界 76 第 1–5 页的输入。

## 从 81 到 80

[一般实数集的上界](upper80/general.pdf)将下面的上界 81 与大小 81 的结构归约及有限反证结合，推出 $N\le80$。[在线正文](upper80/general/proof.md)给出归约的顺序与适用条件。[证书说明](upper80/README.md)解释旧快照中最后一根如何闭合、如何核对两版目录以及哪些部分本次重放过。旧审查的结论仅限当时的文件。

## 上界 81 需要哪些结论

实数解可用保持严格次序的有理解替代，再清除分母。这个步骤只保证存在同基数的整数解。任意删除一个元素可能同时删掉必要的加数，因此仅排除大小 82 并不足以单独给出上界 81。最后一步必须承接 $N\le82$。

| 阅读顺序 | 数学任务 | 依据 |
| --- | --- | --- |
| 1 | 搭建四极值覆盖、剥离及整数化。单用初等论证可达 122 | [总体报告](../baseline/reports/research_report.tex) · [方法说明](../baseline/reports/proof_method_20261016.pdf) |
| 2 | 从初期界经 115、103、100 和逐级估计到 88 | [早期推导](../baseline/reports/upper86_complete_20261005.tex) · [103](../baseline/reports/upper103_from115_20261014.tex) · [100](../baseline/reports/upper100_from103_20261016.tex) · [89](../baseline/reports/upper89_from90_20261018.tex) · [88 补充](../baseline/reports/upper88_leading_overlap_20261018.tex) |
| 3 | 采用修订后的中间结论，处理分支和端点 | [87](../baseline/reports/upper87_adoption_20261019.tex) · [86](../baseline/reports/upper86_adoption_20261019.tex) · [85](../baseline/reports/upper85_adoption_20261019.tex) · [84](../baseline/reports/upper84_adoption_20261019.tex) · [83](../baseline/reports/upper83_complete_20261019.tex) |
| 4 | 排除大小 83，得到 82 | [正文 PDF](../baseline/reports/upper82_complete_20261019.pdf) · [证明及勘误背景](../baseline/verification/upper82_global/proof.md) · [回执](../baseline/results/2026-10-19/upper82/README.md) |
| 5 | 排除大小 82，得到 81 | [正文 PDF](../baseline/reports/upper81_complete_20261021.pdf) · [TeX](../baseline/reports/upper81_complete_20261021.tex) · [修订清单](../baseline/verification/upper81/repairs/repair_manifest.json) · [验证说明](../baseline/verification/upper81/README.md) |

中间阶段这里只列阅读节点。全量输入以 [81 的来源清单](../baseline/data/upper81_sources.json)和 [82 的来源清单](../baseline/data/upper82_global_sources.json)为准。使用早期长稿时须检查后续采用稿和勘误。

## 读旧稿时请先核对

| 位置 | 修正或限制 |
| --- | --- |
| [总体报告第 156 行](../baseline/reports/research_report.tex#L156) | 原剩余类 $C$ 中的元素须在平移后的 $C+\alpha$ 中比较。 |
| [82 稿第 261 行](../baseline/reports/upper82_complete_20261019.tex#L261) | 等式中的常数为 $290+624-1123=-209$。原来的 $-171$ 只给出较松的上界。[81 稿已有勘误](../baseline/reports/upper81_complete_20261021.tex#L519)。 |
| [小秩算术第 96 行](../baseline/verification/upper80/structure_arithmetic.py#L96) | 秩 8 须计入负缺陷，核对 $70-(-8)-51=27<36$。只测 $19<36$ 不足。 |
| [秩 5 的松弛见证](../baseline/data/upper80_rank_gap.json.gz) | 实际 $\lvert D+D\rvert=306$，模型填 326。该点不能实现。整个根另由[完整证书](upper80/general/root.json)处理。 |

上表部分算术由 [check_errata.py](check_errata.py) 独立复核，已接入 `python verify.py check`。对归约条件和实际覆盖的检查过程见[详细审查](audit.md)。原文、历史程序及其哈希保持不变。
