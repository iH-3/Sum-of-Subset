# 上界 80 还缺什么

[已采用的证明](proofs/README.md) · [审查报告](proofs/audit.md) · [条件性研究](research/README.md) · [验证入口](VERIFY.md)

已有 $71\le N\le81$。要证明 $N\le80$，只需排除大小 81。下述两项是沿现有有限模型路线完成该排除所需的独立论证。直接证明原问题也可绕开该模型。

## 一、任意实数集能否归入已检查的有限系统

大小 81 的归约中，去两端各四点后源集有 73 点，继续剥离后的核心有 65 点。必须为每类实数集证明可选用相应的单位、截断、洞数和有限模型。全局适用性目前仍未建立。

| 分支 | 已有论证 | 待核对 |
| --- | --- | --- |
| 小秩或平衡反射 | [小秩接口](baseline/reports/upper80_small_rank_interface_20261024.md) · [算术勘误](proofs/README.md) | 应用反射时确认秩及方向的前提 |
| 至少一侧支撑等差 | [等差支撑分类](baseline/reports/upper80_progression_reduction.md) | 把余下两侧本原、源支撑零洞的情形送入对应模型 |
| 两侧非等差 | [端点与共同单位](baseline/reports/upper80_endpoint_reduction.md) · [高缺陷分支](baseline/reports/upper80_high_kappa_units_20261025.md) | 补齐高低洞的分类，以及到每个终端域的覆盖 |

已有[领先凸包论证](baseline/verification/upper80/research_checkpoint.md#leading-hulls-in-the-size-81-main-domain)以进入主参数域为前提。程序能核对模型内的计算，不能用这些回执反推所有真实集合都进入了模型。

## 二、有限模型中仍有一个开放根

大小 81 的 4,654 个原始根，已有 4,653 个完整闭合记录。唯一剩余的 `(4,142,0)` 表示 $j=4$、模式序号 142、零目标洞。大小 82 的目录也有 4,654 个根，两者的秩和常数不同。

- [完整对账](baseline/verification/upper80/README.md)给出从九个开放根到一个的过程。运行 `python verify.py status` 可重建剩余清单。
- 在该根内，子集和填满整个质量区间。反射后核心秩为 $32-k,32+k$，[秩差证明](baseline/reports/upper80_last_root_rank_gap.pdf)排除了 $k\ge6$。尚须处理 $k=0,1,2,3,4,5$。运行 `python verify.py rank` 只检查这一条件结论。
- $k=5$ 的一个松弛点满足必要不等式，但实际源集只有 306 个二项和，模型填入 326。[补充检查](proofs/check_errata.py)排除该点，其他秩 5 参数仍需检验。

## 从原问题检验模型

[旧模型保存的两个候选](baseline/reports/upper80_physical_realization_20261025.md#where-the-relaxation-loses-the-subset-sum-condition)可直接还原成集合。运行 `python verify.py candidates` 比较完整的 $V(A)$ 与 $4A$，无需重新调用求解器。

| 归档输入 | 最长等差数列 | 不可表示的子集和值数 | 一个漏值 |
| --- | ---: | ---: | ---: |
| [第一组](baseline/results/2026-10-25/upper80/physical_core_mip.json) | 52 | 515 | 2344 |
| [后续组](baseline/results/2026-10-25/upper80/guarded_realization_mip.json) | 41 | 720 | 3297 |

二者均没有 71 项等差数列，所以[长数列特例](research/ap10/proof.md)无法区分它们和真实解。后续若用缺失的四项和排除一族构型，必须证明每个构型存在必需但无法表示的值。仅展示这两个集合的漏值不足以关闭整个根。

## 恢复实验前

先查 [10 月 25 日恢复清单](baseline/results/2026-10-25/upper80/recovery_ledger.json)、[归档回执](baseline/results/2026-10-25/upper80/physical_frontier_receipt.json)和[恢复说明](baseline/verification/upper80/README.md)。清单已登记完成但丢失输出的实验。超时归为未知。旧命令应在 `baseline/` 内执行。早期工作记录保留在[原研究状态](baseline/RESEARCH_STATUS.md)。
