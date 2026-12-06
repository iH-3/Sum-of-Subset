# 研究状态

**目前的全局范围为 $71\le N\le81$。** 上界 81 的报告处理大小 82。推进到 80 需要排除大小 81，这一步有两项独立的未完成工作。

| 未完成工作 | 目前到哪一步 | 依据 |
| --- | --- | --- |
| 排除有限模型的最后一个根 | 4,654 个原始根中已有 4,653 个带完整排除记录。剩下的是 `(4,142,0)`，即 $j=4$、模式序号 142、零目标洞。该根的部分子分支仍开放。 | [根目录的逐阶段对账](verification/upper80/README.md) · [最后一根的研究记录](reports/upper80_physical_realization_20261025.md) |
| 把任意可能的 81 元集合归入已检查的系统 | 已有小秩 7、8 的论证及平衡秩反射。两侧支撑非等差、较小秩侧逆测试失效时，已建立共同单位和两次剥离，排除该分支中较小侧非本原的情形及四个高 $\kappa$ 情形。对至少一侧支撑等差的构型，已证明余下的只可能是两侧本原且源子集和无洞的情形。高低洞分类及各分支到终端模型的完整覆盖仍待补齐。 | [小秩与反射](reports/upper80_small_rank_interface_20261024.md) · [等差支撑的完整分类](reports/upper80_progression_reduction.md) · [端点、共同单位和终端反证](reports/upper80_endpoint_reduction.md) |

## 最后一根已有的证据

对于唯一开放根，设两侧核心秩为 $32-k,32+k$。现在已严格排除全部 $k\ge6$ 的实际构型。剩余为 $k=0,1,2,3,4,5$。在 $k=5$，原根不等式允许证书中所用的整数差为零，验证器已逐条核对该松弛模型的整数见证。这个根上的子集和也已证明填满从负元素总和到正元素总和的整个整数区间。$k=6$ 的反证由 75 条有理线性证书和实际二项和计数组成。[证明 PDF](reports/upper80_last_root_rank_gap.pdf) · [证明源文件](reports/upper80_last_root_rank_gap.tex) · [独立验证入口](verification/upper80/verify_rank_gap.py)

第一版物理模型的整数解满足全部 9,218 条约束。重建它对应的 81 元集合后，2,219 至 2,267 这 49 个整数都是子集和，却全部缺席于四项和集。下一版保存的最后一个可行点也漏掉了 3,166 至 3,185。前一段空缺还排除了同一组外点附近的一族零洞构型。两个更强模型的最终求解均超时，整个根仍然开放。[逐项反证和适用范围](reports/upper80_physical_realization_20261025.md#where-the-relaxation-loses-the-subset-sum-condition)

在已归入主参数域的前提下，领先平移的凸包必须与目标区间相交。旧稿在 $j=2$ 时引用了缺失的分支证书。现在的直接证明在该分支推出同一参数同时满足 $X_v\ge8+w$ 与 $X_v\le5+w$，涵盖两个方向和两种洞数情形。[主参数域的凸包证明](verification/upper80/research_checkpoint.md#leading-hulls-in-the-size-81-main-domain)

后续研究可以从已保存的模型输入和日志继续。部分较晚的实验只有观察记录，原输出已遗失；其中两个任务的最终结果未知。恢复时应以 10 月 25 日的清单判定哪些工作已经做过。两个归档的解包命令见[恢复说明](verification/upper80/README.md)，各任务的证据状态见[恢复清单](results/2026-10-25/upper80/recovery_ledger.json)。

## 已完成的证明

71 元构造和上界 81 的证明、前一步依赖、有限证书与验证入口集中在[项目首页](README.md)。同为 4,654 的两个目录属于不同基数。上界 81 使用的大小 82 目录已全部排除，本文所列的大小 81 目录仍有一个开放根。[大小 82 的完整回执](results/2026-10-21/upper81/normal.json) · [大小 81 的最后一次完整根闭合回执](results/2026-10-24/upper80_extended_windows/canonical_minimizer_packet_receipt.json)

历次推导、阶段性上界和当时的待办保留在[按日期排列的原始记录](https://github.com/iH-3/Sum-of-Subset/blob/0620c0edc2b776556ea27297c29d99e927cb200a/RESEARCH_STATUS.md)。
