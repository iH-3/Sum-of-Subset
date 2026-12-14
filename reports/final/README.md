# 结题报告与原稿索引

**一般实数情形的最大基数为 71。** [结题报告（16 页 PDF）](report.pdf) · [XeLaTeX 源码](report.tex) · [证明与依赖](../../proofs/README.md) · [验证手册](../../VERIFY.md) · [阶段报告](../README.md)

| 先了解什么 | 报告页码 | 进一步核对 |
| --- | --- | --- |
| 为什么 71 个点足够 | 1–2 | [三段覆盖的逐值表示](../../baseline/data/construction71.json) |
| 为什么需要逐级排除，早期证明采用哪一稿 | 3–5 | [旧版审查](../../proofs/audit.md)与[上界 80 的衔接](../../proofs/upper80/README.md) |
| 如何统一整数单位并排除 80 至 73 元 | 6–8 | [结构引理](../../research/README.md)与[73 元的 845 个候选](../../proofs/upper72/README.md) |
| 72 元的四支怎样全部排除 | 9–12 | [四支条件](../../proofs/size72/README.md)、[整数证书与最后的矛盾](../../proofs/upper71/README.md) |
| 已分类的极值集与两个独立特例 | 13–14 | [四个端点构造及分类范围](../../RESEARCH_STATUS.md) |
| 算术复算、原稿页码与勘误 | 15–16 | [各步复算命令](../../VERIFY.md)、[勘误算术](../../proofs/check_errata.py) |

## 版本和采用范围

结题所据的[版本 8e1b74d](https://github.com/iH-3/Sum-of-Subset/tree/8e1b74d7c09f4d50015680f7dfdf053891f7341e)含 1,407 个文件。其中 54 份 PDF 共 797 页，含历次修订、独立特例和一张插图。下表逐份列出用途。[机器可读目录](catalogue.csv)另给出原路径、总页数、选入范围和 SHA-256。统计截止于结题报告加入前。

- **A–F** 按证明顺序选入 38 份共 351 页。除 A02 节选外均为全文。合订本前 16 页是结题报告，合订页码从 1 连续计数。各篇内部引用仍按原文页码。对更早引理、附属文稿和有限证书，按[证明目录](../../proofs/README.md)追溯。
- **G** 两个等差特例独立成立，一般结论不依赖它们。**H** 保留历史稿和中期材料。H11 的未决根已由 [D01 及末根证书](../../proofs/upper80/README.md)处理，H13 的 74 为中期上界。
- 阅读 A02 时需按[剥离勘误](../../baseline/reports/proof_review_20261014.md)平移剩余类。C06 的端点常数采用 C07 的修正。小秩算术和松弛模型的差异见报告第 16 页。独立检查部分计算不能替代原稿中的数学归约。

## 如何生成合订本

在仓库根目录运行 `python reports/final/reader.py`，仅用 Python 3.10+ 标准库核对上述 54 份源文件的散列和选页范围。若要生成带书签的 367 页阅读本，可在虚拟环境中运行下列命令。输出须指定新文件名。

```sh
python -m pip install PyMuPDF==1.26.6
python reports/final/reader.py ../Sum-of-Subset-Proofs.pdf
```

[生成程序](reader.py)会核对页数、书签和链接目标。合订本中，报告指向所选论文的链接改为页内跳转。程序、证书及未收录的材料仍链接到 GitHub。合订本可按需生成，仓库只存一次各篇原稿。

单独重编结题报告时，在本目录用 XeLaTeX 连续编译 `report.tex` 两次。排版使用 Noto Serif CJK SC 和 Noto Sans CJK SC，缺少时分别尝试宋体和微软雅黑。第 2 页复用[三段覆盖图](../2026-12-14/figures/cover71.pdf)。重编后请检查页数和分页。核验数学证书无需安装排版工具或 PyMuPDF。

## A　初等方法与上界 115

| 编号 | 原稿 | 原稿页数 | 合订页码 |
| --- | --- | ---: | ---: |
| A01 | [构造族、四极值覆盖与初等上界 122](../../baseline/reports/research_report.pdf) | 9 | 17–25 |
| A02 | [上界 115 所用的第一部分（按勘误阅读）](../../baseline/reports/upper86_complete_20261005.pdf) | 151 | 26–32（原稿 6–12） |

## B　从 115 到 88

| 编号 | 原稿 | 原稿页数 | 合订页码 |
| --- | --- | ---: | ---: |
| B01 | [从 115 到 103](../../baseline/reports/upper103_from115_20261014.pdf) | 12 | 33–44 |
| B02 | [从 103 到 100](../../baseline/reports/upper100_from103_20261016.pdf) | 8 | 45–52 |
| B03 | [从 100 到 99](../../baseline/reports/upper99_from100_20261016.pdf) | 8 | 53–60 |
| B04 | [从 99 到 98](../../baseline/reports/upper98_from99_20261016.pdf) | 9 | 61–69 |
| B05 | [从 98 到 97](../../baseline/reports/upper97_from98_20261016.pdf) | 9 | 70–78 |
| B06 | [从 97 到 96](../../baseline/reports/upper96_from97_20261016.pdf) | 9 | 79–87 |
| B07 | [从 96 到 95](../../baseline/reports/upper95_from96_20261016.pdf) | 8 | 88–95 |
| B08 | [从 95 到 94](../../baseline/reports/upper94_from95_20261016.pdf) | 7 | 96–102 |
| B09 | [从 94 到 93](../../baseline/reports/upper93_from94_20261016.pdf) | 7 | 103–109 |
| B10 | [从 93 到 92](../../baseline/reports/upper92_from93_20261016.pdf) | 9 | 110–118 |
| B11 | [从 92 到 91](../../baseline/reports/upper91_from92_20261017.pdf) | 9 | 119–127 |
| B12 | [从 91 到 90](../../baseline/reports/upper90_from91_20261018.pdf) | 8 | 128–135 |
| B13 | [从 90 到 89](../../baseline/reports/upper89_from90_20261018.pdf) | 6 | 136–141 |
| B14 | [上界 88 的前置分类](../../baseline/reports/upper88_progress_20261018.pdf) | 9 | 142–150 |
| B15 | [上界 88 的首项交叠](../../baseline/reports/upper88_leading_overlap_20261018.pdf) | 5 | 151–155 |

## C　修订采用稿与上界 81

| 编号 | 原稿 | 原稿页数 | 合订页码 |
| --- | --- | ---: | ---: |
| C01 | [上界 87 的修订采用稿](../../baseline/reports/upper87_adoption_20261019.pdf) | 7 | 156–162 |
| C02 | [上界 86 的修订采用稿](../../baseline/reports/upper86_adoption_20261019.pdf) | 8 | 163–170 |
| C03 | [上界 85 的修订采用稿](../../baseline/reports/upper85_adoption_20261019.pdf) | 8 | 171–178 |
| C04 | [上界 84 的修订采用稿](../../baseline/reports/upper84_adoption_20261019.pdf) | 7 | 179–185 |
| C05 | [上界 83 的结构归约与有限证书](../../baseline/reports/upper83_complete_20261019.pdf) | 29 | 186–214 |
| C06 | [上界 82 的结构归约与有限证书](../../baseline/reports/upper82_complete_20261019.pdf) | 10 | 215–224 |
| C07 | [上界 81 的结构归约与有限证书](../../baseline/reports/upper81_complete_20261021.pdf) | 8 | 225–232 |

## D　一般上界 80 与有限证书

| 编号 | 原稿 | 原稿页数 | 合订页码 |
| --- | --- | ---: | ---: |
| D01 | [上界 80 的一般实数归约与证书衔接](../../proofs/upper80/general.pdf) | 10 | 233–242 |
| D02 | [上界 80 的十一月证明与有限模型](../../proofs/upper80/nov/reports/upper80_complete_20261101.pdf) | 12 | 243–254 |

## E　共同整数格与上界 76

| 编号 | 原稿 | 原稿页数 | 合订页码 |
| --- | --- | ---: | ---: |
| E01 | [共同单位与半径界](../../research/lattice/proof.pdf) | 11 | 255–265 |
| E02 | [外点整性与活动平移](../../research/lattice/outer.pdf) | 11 | 266–276 |
| E03 | [延长区间与活动数下界](../../research/coverage/proof.pdf) | 10 | 277–286 |
| E04 | [排除 80 元及 79 元五种排列的来源](../../proofs/upper79/proof.pdf) | 11 | 287–297 |
| E05 | [逐一排除 79、78、77 元](../../proofs/upper76/proof.pdf) | 15 | 298–312 |

## F　从 76 到精确值 71

| 编号 | 原稿 | 原稿页数 | 合订页码 |
| --- | --- | ---: | ---: |
| F01 | [排除 76 元并归约 75 元](../../proofs/upper75/proof.pdf) | 11 | 313–323 |
| F02 | [排除 75 元并归约 74 元](../../proofs/upper74/proof.pdf) | 9 | 324–332 |
| F03 | [排除 74 元的七个分支](../../proofs/upper73/proof.pdf) | 5 | 333–337 |
| F04 | [73 元归约与原点对称情形](../../proofs/size73/proof.pdf) | 8 | 338–345 |
| F05 | [排除 73 元](../../proofs/upper72/proof.pdf) | 6 | 346–351 |
| F06 | [72 元归约与子集和满区间](../../proofs/size72/proof.pdf) | 7 | 352–358 |
| F07 | [排除 72 元与固定内层的极值集](../../proofs/upper71/proof.pdf) | 9 | 359–367 |

## G　独立等差特例

| 编号 | 原稿 | 原稿页数 | 合订页码 |
| --- | --- | ---: | ---: |
| G01 | [特例：内部在短等差数列中](../../research/interval/interval.pdf) | 5 | 未收录 |
| G02 | [特例：集合含长等差数列](../../research/ap10/ap10.pdf) | 7 | 未收录 |

## H　历史文稿、阶段报告和插图

| 编号 | 原稿 | 原稿页数 | 合订页码 |
| --- | --- | ---: | ---: |
| H01 | [方法简述](../../baseline/reports/proof_method_20261016.pdf) | 6 | 未收录 |
| H02 | [十月上界链审查](../../baseline/reports/proof_audit_20261018.pdf) | 6 | 未收录 |
| H03 | [早期上界 85 汇编，采用 C03 的接入说明](../../baseline/reports/upper85_consolidated_20261005.pdf) | 91 | 未收录 |
| H04 | [早期上界 84 补充，采用 C04 的接入说明](../../baseline/reports/upper84_supplement_20261005.pdf) | 73 | 未收录 |
| H05 | [上界 84 核验包中的历史文稿](../../baseline/verification/upper84/proof/report.pdf) | 73 | 未收录 |
| H06 | [大小 84 的部分排除](../../baseline/reports/upper83_progress_20261019.pdf) | 6 | 未收录 |
| H07 | [大小 84 的全秩截断](../../baseline/reports/upper83_fullrank_20261019.pdf) | 7 | 未收录 |
| H08 | [大小 84 的尾部分支](../../baseline/reports/upper83_tail_20261019.pdf) | 6 | 未收录 |
| H09 | [大小 83 的 alpha 分支](../../baseline/reports/upper82_alpha_20261019.pdf) | 5 | 未收录 |
| H10 | [大小 83 的 C5t 分支](../../baseline/reports/upper82_c5t_20261019.pdf) | 5 | 未收录 |
| H11 | [大小 81 尚有未决根时的进度](../../baseline/reports/upper80_progress_20261023.pdf) | 3 | 未收录 |
| H12 | [旧末根的大秩差特例](../../baseline/reports/upper80_last_root_rank_gap.pdf) | 2 | 未收录 |
| H13 | [中期报告，结论截至上界 74](../../reports/2026-12-14/interim.pdf) | 6 | 未收录 |
| H14 | [中期报告三段覆盖的矢量插图](../../reports/2026-12-14/figures/cover71.pdf) | 1 | 未收录 |
