# 结题与阶段报告

[项目首页](../README.md) · [证明与依赖](../proofs/README.md) · [研究结论](../RESEARCH_STATUS.md) · [核验方法](../VERIFY.md)

## 2026 年 12 月 14 日 · 结题报告

[一般实数情形的最大基数（16 页 PDF）](final/report.pdf) · [XeLaTeX 源码](final/report.tex) · [全部 54 份原稿和合订方法](final/README.md)

原问题的答案为 **71**。报告先给出可直接验证的构造，再按上界 122、115、81、80 至 71 梳理证明及计算依据。第 12 页给出最后三个分支的手算反证。第 13 页的四种选择以包含指定的 69 点为前提。一般极值集的完整分类仍未确定。

以下按时间倒序保留各阶段论文。旧稿的“剩余分支”可按[研究结论](../RESEARCH_STATUS.md)查到后续处理。

## 2026 年 12 月 14 日 · 最大基数为 71

[最后一步与极值集示例（PDF，9 页）](../proofs/upper71/proof.pdf) · [源码](../proofs/upper71/proof.tex) · [四份整数证书](../proofs/upper71/README.md) · [复算表](../proofs/upper71/result.txt)

第 1 页给出 71 元构造。第 2 至 5 页从前稿四支推出三组更强的参数限制。第 6 至 7 页用相邻两段覆盖排除三组，得到 $N=71$。第 8 页说明 `python verify.py upper71` 的核验范围。第 9 页给出固定中间 69 点时所有可能的端点。此前各级上界按[证明目录](../proofs/README.md)顺序查阅。

## 2026 年 12 月 14 日 · 七十二元解的符号分布与子集和

[研究报告（PDF，7 页）](../proofs/size72/proof.pdf) · [源码](../proofs/size72/proof.tex) · [证书与分支](../proofs/size72/README.md) · [复算表](../proofs/size72/result.txt)

72 元可行集的非零点必须分成 35 个与 36 个，归一化后子集和没有缺口。第 1 页给出核心二和的必含区间，第 2 至 6 页证明归约，第 7 页列出四支。`python verify.py size72` 复核这些必要条件。这四支均由下一稿排除。

## 2026 年 12 月 14 日 · 上界降至 72

[排除 73 元的证明（PDF，6 页）](../proofs/upper72/proof.pdf) · [源码](../proofs/upper72/proof.tex) · [整数证书与枚举](../proofs/upper72/README.md) · [复算表](../proofs/upper72/result.txt)

该阶段的范围为 **$71\le N\le72$**。第 2 页从对侧极点导出第四个平移，第 3 至 4 页给出六支的整数反证或参数界，第 5 至 6 页直接排除 845 个完整候选。运行 `python verify.py upper72` 可复核新增步骤。

## 2026 年 12 月 14 日 · 73 元归约与对称情形

[研究报告（PDF，8 页）](../proofs/size73/proof.pdf) · [源码](../proofs/size73/proof.tex) · [复算说明](../proofs/size73/README.md)

若 $A=-A$，最大值恰为 71。当时一般情形为 $71\le N\le73$。第 6 页列出 73 元的六个未决分支，第 7 页给出二重和集的必要区间，第 8 页逐个排除剩余对称候选。

## 2026 年 12 月 14 日 · 上界降至 73

[后续证明（PDF，5 页）](../proofs/upper73/proof.pdf) · [源码](../proofs/upper73/proof.tex) · [验证材料](../proofs/upper73/README.md)

中期报告留下的三种 74 元排列均已排除。该阶段的范围为 $71\le N\le73$。运行 `python verify.py upper73` 可复核七个分支的整数反证。

## 2026 年 12 月 14 日 · 上界为 74 时的中期报告

**[阅读中期报告（PDF，6 页）](2026-12-14/interim.pdf)** · [XeLaTeX 源码](2026-12-14/interim.tex) · [所据版本 3119cbc](https://github.com/iH-3/Sum-of-Subset/tree/3119cbcdf84f7029a23c1836a8e01148cf60452d)

报告给出 $71\le N\le74$ 的证明概要。先读第 1 页可以直接核对下界。审查上界时，第 2 页表格中的链接通向各级原稿。第 4、5 页记录了当时对 74 元的必要条件。

| 页 | 问题 | 详细材料 |
| ---: | --- | --- |
| 1 | 怎样用 71 个点覆盖全部 3,349 个子集和？ | [逐值表示](../baseline/data/construction71.json) |
| 2 | 从实数集合到整数格、从上界 81 到 74，分别用了哪些结论？ | [结构引理](../research/lattice/README.md) · [上界证明顺序](../proofs/README.md) |
| 3 | 75 元第一支的首个截点为什么至多留下 18 项？ | [前稿的位置分类](../proofs/upper75/frontier.json) · [三个反证](../proofs/upper74/size75.json) |
| 4 | 如何由 962 种排列得到三种未决排列？ | [核验程序](../proofs/upper74/check.py) · [逐行统计](../proofs/upper74/result.txt) |
| 5 | 质量界强制哪些整数存在？核心数如何按正负项数拆分？ | [分拆枚举器](../proofs/upper74/cores74.py) · [独立计数测试](../tests/test_interim_20261214.py) |
| 6 | 补回十六个点后怎样检查完整覆盖？ | [漏掉中段的例子](../research/lattice/proof.pdf) · [后续排除](../proofs/upper73/README.md) |

**复核范围**　报告正文中的 48 项测试对应证明版本 `3119cbc`。[报告提交 260c6e6](https://github.com/iH-3/Sum-of-Subset/commit/260c6e6cdff926d313fe9004f5ce47eb96475de7)又加入三项独立核对，合计 51 项。仓库根目录执行 `python verify.py upper74` 复算从上界 75 到 74 的新增算术，执行 `python verify.py test` 另可检查本报告的表格。历史长重放的范围见[验证手册](../VERIFY.md)。

**编译**　在 `reports/2026-12-14/` 中连续运行两次 `xelatex interim.tex`。使用思源宋体、黑体的 Noto CJK 版本或 Windows 宋体和微软雅黑。保留 [71 元构造的矢量图](2026-12-14/figures/cover71.pdf) 可复现图示。只下载源文件时，同一组覆盖区间以公式显示。

## 早期材料

[原仓库报告目录](../baseline/reports/)和[原始回执](../baseline/results/)保留当时文件。旧版上界 81 及开放根只描述相应版本。对照旧稿时，先看[原快照审查](../proofs/audit.md)与[上界 80 的衔接](../proofs/upper80/README.md)，再按[证明目录](../proofs/README.md)查后续采用的版本。
