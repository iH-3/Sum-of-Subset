# 一般实数集的上界和证书复核

先读包内 Sum-of-Subset-general.pdf。主张为计算机辅助的 $71\le N\le80$，使用下列两份来源及本稿的归约。精确最大值未知。该数值上界已在 V 中提出。本包没有更改 R 的历史状态声明。文稿和证书必须合读，程序无法证明归约文字本身。

## 版本和目录

- R 为 [iH-3/Sum-of-Subset 的固定版本](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1)。repo/ 只包含此次依赖的文件和说明。旧链接可能指向未收录的其他研究材料，完整历史见固定版本。
- V 为基于 c0f638e626151f3d8c45dc3e0275d69e494b93f0 的 upper80_complete_20261101_verification.zip。nov/ 是原包展开内容。这里的 11 月稿及证明包不属于 R 的 main。请勿将 V 的根数与 R 的部分回执相加。
- general/ 含本文的 Markdown、可单独编译的 XeLaTeX 源文件、脚本、三份结果与补丁。编译需安装 Noto Sans CJK SC。SHA256.json 记录压缩包内其他文件的摘要，供检查传输和误改。它本身没有数字签名。

## 复验

从解压目录运行。Python 3.10 以上，64 位，标准库。高级证明包解压和解析期间需要数 GB 可用内存。Windows 可用 py -3 替换 python。顺序运行可以降低峰值内存。

```sh
python -I -S -B general/verify.py --files-only
python -I -S -B general/verify.py
```

第一条仅检查文件。第二条还执行以下三项，并和随附的结果逐字段比较。需要复查单项时只运行对应命令即可。

```sh
python -I -S -B general/bridge.py repo
python -I -S -B general/catalogue.py repo nov
python -I -S -B general/last_root.py repo nov
```

1. bridge.json 对应前缀上下界、等差方向、低松弛和本稿的结构算术。高缺口段的 352 是不加 $I$ 的下界，394 和 434 是加 $I$ 后的下界。脚本调用 R 的核验器。本稿使用的秩 8 代价另行验算。
2. catalogue.json 对应清单和目录对照。重算普通、优化两组各 12 项有限摘要并核对旧基线，按 R 的模式顺序逐项检查 V 的三层覆盖和反射来源。它不重复重放所有线性组合。比较模型时已排除固定形式的缓存、被禁用的分支及模块说明。
3. root.json 对应 R 的 (4,142,0) 原始断点与 V 的新树。initial_ranks 是原始 k 区间，ranks 是根节点推导后的区间。脚本独立遍历树并构造互补分支，调用 V 的逐行几何及整数算术检查器。它没有独立重写所有几何规则。

想重放 V 的全部历史有限证明时，在全新解压目录另行执行下列命令。耗时比常规检查长。该选项还将核验新输出与固定数学摘要相符。它使用 V 的原始驱动程序，会在解压目录生成本地结果。R 的大型密度基例在常规检查中使用旧回执，如需独立复算可单独执行第二条。无需网络、线性规划器或重新搜索。

```sh
python -I -S -B general/verify.py --full
python -I -S -B repo/verification/upper80/density.py
```

## 证明与代码位置

| 正文 | 依据与具体位置 |
|---|---|
| 第 1、2 页 | R 的 reports/upper81_complete_20261021.tex 第 27–41 行，reports/research_report.tex 第 118–185 行，reports/upper103_from115_20261014.tex 第 214–277 行。下界的表示表在 nov/data/construction71.json。|
| 第 3 页 | R 的 reports/upper103_from115_20261014.tex 第 278–339 行，reports/upper86_complete_20261005.tex 第 4096–4112 行。使用本稿的 73 点常数、前缀保留项和负缺陷允许值。边界见 reports/upper80_small_rank_interface_20261024.md 的 Rank 7 和 Rank 8。|
| 第 4 页 | R 的 reports/upper80_progression_reduction.md 全文，verification/upper80/verify_ap_units.py；reports/upper80_high_kappa_units_20261025.md 中四行阈值和单位比。双侧门槛分支无需额外假定较小秩对应较小支撑。|
| 第 5、6 页 | R 的 reports/upper80_endpoint_reduction.md 第 1–3 节，reports/upper80_pre_G_dependency_audit_20261024.md 的 Ordinary individually primitive non-AP cores；reports/upper80_progress_20261023.tex 第 24–76、177–185 行，verification/upper80/profiles.py 的 expected_round 和 replay_claim。新算术位于 general/bridge.py。|
| 第 7 页 | R 的 reports/upper83_progress_20261019.tex 第 67–163 行，reports/upper83_tail_20261019.tex 第 120–128 行，reports/upper82_complete_20261019.tex 第 103–124 行。小松弛仅用 repo/data/upper80_low_slack_20261024.json.gz 及 repo/verification/upper80/low_slack.py。V 中的另 88 个例外模型不是本稿用的这 88 份证书。|
| 第 8 页 | R 的 verification/upper80/research_checkpoint.md 中 Leading hulls in the size-81 main domain；reports/upper81_complete_20261021.tex 第 296–344 行；verification/upper84/progress85/common/raw_gap_inventory.md 三个原始空隙。首项凸包相交和实际命中要分别使用。|
| 第 9 页 | R 的 reports/upper81_complete_20261021.tex 第 345–438 行；V 的 verification/upper80/STRUCTURAL_PROOF.md 第 58–94、234–259、286–650 行，model.py 的 base_build、static_rank_rows、build，uniform_system.py 的 interpolate、build，verify_bulk.py 的 replay 及 verify_advanced.py 的 step_replay、balanced_reflection。|
| 最后根 | R 的 verification/upper80/verify_rank_gap.py 第 85–96 行给出原始断点选法。V 的 verification/upper80/advanced_complete.json.gz 提供没有额外秩限制的对应树。根的正负号、j、索引和完整模式必须同时匹配。|

[Stanchescu 推论 2](https://matwbn.icm.edu.pl/ksiazki/aa/aa75/aa7526.pdf) 的共同差取所有差的最大公因数，采用严格充分条件 $\kappa<\min(u,v)-2$。[Carpenter、Defant、Kravitz 定理 1.1](https://arxiv.org/pdf/2605.05498) 的稳定性允许超额至多 $r-4$。归一后正整数序列质量至多 $T_r+r-4$ 时，若首次断开出现在第 i 项，单调偏差会花费至少 $r-1$，故支撑完整。

## 版本差异和修订

R 中 verification/upper80/structure_arithmetic.py 第 96 行的 19 只检验了更弱的数值条件。正确上限为 $70+8-51=27<36$。第 3 页及 bridge.py 已使用 27。general/rank8.patch 相对于 R 根目录，已通过 git apply --check。R 的文本论证正确。为保留证据的一致性，repo/ 中保持原文件，补丁可在另一份检出上使用。

V 的普通回执为 PASS_COMPLETE_FINITE_REPLAY_WITH_RETRIED_CONTROLS，优化回执为 PASS_COMPLETE_FINITE_REPLAY，原件在 nov/results/2026-11-01/upper80/。正常模式曾重试负控制。两次的有限摘要相同。完整证书的状态需结合书面引理使用，随机回归与部分状态码单独不能推出全局上界。
