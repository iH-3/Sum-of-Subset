# Sum-of-Subset 长等差数列定理

结论、数学归约和计算原理见 proof.md 及 ap10.tex。若可行实数集的大小为 n≥72，则它不包含 n−10 项等差数列。普通问题 N≤80 不由此推出。

## 文件和复现

Python 3.10+ 与支持 C++17 的 g++。无需网络、求解器或第三方 Python 包。Windows 可用 64 位 MinGW-w64。可用环境变量 CXX 指定编译器路径，JOBS 设并行进程数。完整验证会执行数十亿次精确换基。先做轻量检查可避免重复计算。

```sh
python verify.py --inventory
python probes.py
python verify.py --sample
python verify.py
```

- 第一条验证秩参数清单、部分算术不等式、四项比较分类以及下界的 3,349 个目标。第二条从附带的两个历史点独立计算最长等差数列和所有遗漏值数量。
- 第三条编译统一程序，在两项已知 71 元正对照、各位置类型与切换遍历方向处做抽查。最后一条编译并从第一原理重放全部反证。各行直接运行，绝不根据 reference.csv 跳过搜索。程序从参考文件读取的是遍历方向和待核对的统计量，参数全集由 Python 另行生成。方向只决定先枚举哪侧。
- 只有 FULL REPLAY OK 对应本定理的完整重放。异常退出、幸存解、行数不符或计数不符会使驱动程序失败。对照固定已知可行解，要求恰有一个联合分支留下。幸存只表示必要条件未排除，不能用来构造新下界。
- 此次所有 5,419 个参数行在分型版本上均已实际完成。合并版复用了相同的精确字典和分支逻辑，抽查 14 行所得四个计数逐项相同。未再重复跑全部 5,419 行。reference.csv 是运算回执，单凭这些计数不能证明穷尽性。脚本没有使用预存无解状态作剪枝。
- ap10.tex 使用 XeLaTeX 与 Noto Sans CJK SC 字体。SHA256SUMS 核对交付内容完整性。

## 数学论证与程序的对应

| 位置 | 用途 |
|---|---|
| cover.cpp 第 30 行 LP | 非负变量的精确有理可行性字典 |
| 第 72 行 build | 两向 13 个区间、78 个孤立标签及负侧延伸所需的额外标签 |
| 第 103 行 refine、第 124 行 aggregate | 单个空隙与一组空隙分别计数 |
| 第 153 行 test | 首个主链区间前的必要条件，逐格分支及负目标检验 |
| 第 222 行 interleaved_check、第 239 行 phase_check | 穿插和非穿插时的整性推断 |
| 第 271 行 walk | 两条有序链的子序列及合并次序 |
| 第 308 行 main | 真实位置对应的十个非负间距、秩参数及两种对照 |

reference.csv 每行字段为 r、s、pattern、initial、first_paths、path_pairs、survivors、pivots。依次为数列留在 D 中的正负秩、位置类型、首个搜索方向、该侧的终止序列数、两向序列对数、未排除数、换基总数。pattern 为 −1 表示两点分侧，0 表示同侧，1 到 7 表示负侧四极值中数列项的位置掩码。对应的参数行数为 331 及 8 组各 636 行。两向序列对合计 239,722，幸存数零。部分行在形成序列对之前即终止。

## 两个历史松弛点的可复核比较

仓库 [iH-3/Sum-of-Subset](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1)，审查提交 df8511579988f89593eb4721cf8ae21693d6dea1。下界来源是 data/construction71.json。对照材料位于 results/2026-10-25/upper80/physical_core_mip.json 及同目录 guarded_realization_mip.json，原文讨论见 reports/upper80_physical_realization_20261025.md 第 136 行起。

两组集合由 verification/upper80/continuation_20261025/check_physical_candidate.py 第 44 行 actual_sets 和第 81 行 saved_point 还原。probes.json 保存输入文件 SHA-256、还原的元素及独立计算结果。若已有匹配快照，可用 python probes.py 仓库根目录 重新提取。比较过程中不调用整数规划求解器。longest 给出最长等差数列的项数、起点和公差；first、last 为所有遗漏值中的最小与最大值，两者之间未必处处遗漏。一般上界仍需新的论证，两个旧点都不是原问题反例。
