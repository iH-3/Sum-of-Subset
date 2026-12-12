# 大小 81 的排除研究

研究目标是 $N\le80$。目前全局上界为 81。[尚缺的结构归约](../../RESEARCH_STATUS.md)

## 原始根的对账

根编号写成 `(j, i, p)`。在给定 $j$ 后，$i$ 是程序依次生成的完全整数模式和部分整数模式的零基序号。$p=0$ 表示零目标洞，$p=1$ 表示正目标洞。只有覆盖整个参数域的反证才能从未闭合清单中删去该根。

| 归档依据 | 该步完整排除的原始根 | 仍开放 |
| --- | --- | ---: |
| [基础回放](../../results/2026-10-24/upper80_research/partial_normal.json) | 4,640 个直接根和 5 棵完整分支树 | 9 |
| [扩展窗口](../../results/2026-10-24/upper80_extended_windows/closure_receipt.json) | `(5,256,0)`、`(5,266,0)`、`(5,268,0)`、`(5,270,0)`、`(6,436,0)`，最后一根合并秩 0 至 7 的全部切片 | 4 |
| [12 支联合覆盖](../../results/2026-10-24/upper80_extended_windows/gap_packet_receipt.json) | `(5,413,0)` | 3 |
| [正洞根全部切片](../../results/2026-10-24/upper80_extended_windows/canonical_positive_packet_receipt.json) | `(4,142,1)` | 2 |
| [四支极小值覆盖](../../results/2026-10-24/upper80_extended_windows/canonical_minimizer_packet_receipt.json) | `(5,219,0)` | 1 |

从仓库根目录运行 `python -I -S -B verification/check_status.py` 可从归档核对上述记录。逐条复核局部证书时，使用相应包的入口：[基础](replay_partial.py)、[扩展窗口](verify_extended_windows.py)、[12 支](verify_extreme_gap.py)、[正洞](verify_canonical_positive.py)、[极小值](verify_canonical_minimizer.py)。单独的 [check.py](check.py) 只检查辅助引理。

## 最后一根的核心秩

该根内两侧核心秩为 $32-k,32+k$。高于 6 的 $k$ 由整个根的线性约束排除。$k=6$ 的二项和计数逼出 $H=1$，但 $M_s-43$ 必定缺席于 $D+D$，使得 $H\le0$。只余 $k=0$ 至 $5$。从仓库根目录运行以下命令可从证明记录重建约束并重放这次排除，无需解包工作目录或安装求解器。[证明](../../reports/upper80_last_root_rank_gap.pdf)

```sh
python -I -S -B verification/upper80/verify_rank_gap.py
```

## 恢复最后一根

唯一开放的原始根是 `(4,142,0)`。两个归档互补。第一条命令恢复 10 月 24 日的 34 个断点、两份分支元数据、两份已有的诊断结果和续研清单，第二条恢复 10 月 25 日的数值模型输入、日志和诊断。命令均从仓库根目录运行，仅解包，输出按日期分开。

```sh
python -B verification/upper80/restore_frontier.py .work/upper80/next80
python -B verification/upper80/continuation_20261025/restore_physical_frontier.py .work/upper80/next81
```

10 月 24 日断点里的运行状态仅对应归档当时。后续观察到完成的四个极小值情形、两个源条件分支、49 个初始线性规划子问题和三个数值诊断均已登记。恢复后的树应与[10 月 25 日清单](../../results/2026-10-25/upper80/recovery_ledger.json)和[物理模型归档回执](../../results/2026-10-25/upper80/physical_frontier_receipt.json)一起使用。部分任务的较晚输出已遗失，旧树中的待运行标记不能单独作为重启依据。

[最后一根的数学模型](../../reports/upper80_physical_realization_20261025.md) · [既有结构估计与推导笔记](research_checkpoint.md) · [历史工具和命令](https://github.com/iH-3/Sum-of-Subset/blob/0620c0edc2b776556ea27297c29d99e927cb200a/verification/upper80/README.md)
