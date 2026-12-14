# 验证手册

[项目首页](README.md) · [结题报告](reports/final/report.pdf) · [报告与所据版本](reports/README.md) · [证明依赖](proofs/README.md)

所有命令都在仓库根目录运行。日常检查只需 Python 3.10+ 标准库。Linux 和 macOS 可将 `python` 换成 `python3`。在 Windows 命令提示符中可用 `verify_windows.bat upper71` 核对最新一步，双击 [verify_windows.bat](verify_windows.bat) 则运行默认检查。

## 核对原稿和结题报告

`python reports/final/reader.py` 对照[原稿清单](reports/final/catalogue.csv)检查结题所据版本的 54 份 PDF。`python -m unittest discover -s tests -p test_final_report.py` 将报告中的表格与复算记录、直接计算的集合对照。两项检查的范围限于文档与所引数据。生成带书签的合订本见[原稿索引](reports/final/README.md)。

## 首次复核

```sh
python verify.py status
python verify.py upper71
```

第一条核对构造及历史回执。输出中 `written_bounds` 为 `[71, 71]`，`construction.identities_checked` 为 `3349`。`size72.remaining_rank_cases` 与 `upper71.size72_rank_cases_closed` 同为 4，`upper71.size72_remaining` 为 0。此命令不重算上界。

第二条从前稿重建不等式，核对[最后一步的四份证书](proofs/upper71/README.md)并逐字比对[复算表](proofs/upper71/result.txt)。计算结束后一次显示结果。程序沿用前稿的前缀数值引理。证明的第 3 至 7 页解释计数方法和最后的手算反证。

| 看到的输出 | 含义 |
| --- | --- |
| `PASS_SIZE72_ENDS` | 全部四支都已核对，55 个子分支矛盾，另三组交给相邻两段的覆盖引理 |
| `94 982 22396 4720 0` | 从 94 种 $T$ 得 982 组最大值配对、22,396 组参数，第一段余 4,720 组，同时满足两段者为零 |
| `PASS_UPPER71_STEP` | 末段核验通过，72 元已排除。一般结论还依赖[上界 72 与更早各步](proofs/README.md) |

`python verify.py check` 连同前稿前缀、对称穷举及上界 79 以来的各步一起计算。需要重放更早的有限计算时，使用 `python verify.py replay upper71`。即使全部通过，仍须查阅各级原稿中从数学条件推出有限问题的论证。

[最后一步的独立测试](tests/test_upper71.py)可用 `python -m unittest discover -s tests -p test_upper71.py -v` 单独运行。它直接核对不对称集合的四重和、反证前提、末段枚举以及第 9 页的四种构造与邻近反例。前两稿的独立测试分别核对 [2,304 组 72 元候选](tests/test_size72.py)与 [845 组 73 元候选](tests/test_upper72.py)。

## 日常命令

| 命令 | 检查范围 |
| --- | --- |
| `python verify.py` 或 `python verify.py status` | 核对全部 3,349 条构造表示、两级来源、主目录及回执摘要 |
| `python verify.py check` | 在默认检查上增加上界 79、76、75、74、73、72 和 71 的计算、72 元归约、73 元分类与对称穷举、三份前置文稿的复算、勘误算术、两项特例的包哈希、参数清单及两个旧候选的原问题检验 |
| `python verify.py test` | 运行入口、链接、基线和错误处理的回归测试，并独立核对[中期报告的分表](tests/test_interim_20261214.py) |
| `python verify.py set -1/2 0 1/2` | 精确计算所给有理数集的子集和及四重和，输出首个漏值与漏值数 |
| `python verify.py candidates` | 仅从基线还原两个旧候选，核对文件哈希、元素和缺失值统计 |

检查指定集合时，退出码 0 表示满足包含关系，1 表示给定集合违反包含关系，2 表示输入错误或检查未完成。元素须互异。有理数写成分数字符串。子集和超过默认的一百万个状态会中止，不能据此排除该集合。需要从 JSON 读取或修改限制时，使用 [check_set.py](baseline/verification/check_set.py)。

## 按证明分步复算

| 命令 | 检查范围 |
| --- | --- |
| `python verify.py upper71` | 重建四支，核对[上界 71](proofs/upper71/README.md)的预备反证、2,773 条计数不等式、各分支和末段引理 |
| `python verify.py size72` | 核验[72 元归约](proofs/size72/README.md)的前缀、986 种排列、702 种插法、分支覆盖与四支参数范围 |
| `python verify.py upper72` | 重建六支，检查[上界 72](proofs/upper72/README.md)的 1,653 条计数不等式、子支反证及最终枚举 |
| `python verify.py size73` | 重建 986 种排列、检查交给下一步的六支条件，并逐项排除 73 元对称解 |
| `python verify.py upper73` | 重建前稿的排列与位置，再核验[上界 73](proofs/upper73/README.md)的七个反证。单步命令沿用前稿的前缀数值引理 |
| `python verify.py upper74` | 核验[上界 74](proofs/upper74/README.md)。`PASS_UPPER74_STEP` 表示 75 元余下三支已排除，`PASS_SIZE74_REDUCTION` 表示另已核对 74 元的 962 种排列及三条未决记录 |
| `python verify.py upper75` | 核验[上界 75](proofs/upper75/README.md)，含 76 元的全部 470 种排列、75 元的 468 个排除及余下三种位置的满区间条件。末尾为 `PASS_UPPER75_STEP` |
| `python verify.py upper76` | 核验[三次降界](proofs/upper76/README.md)，包括 79 元剩余五种排列、78 与 77 元的前缀和全部整数反证。依次输出 `PASS_UPPER78_STEP`、`PASS_UPPER77_STEP`、`PASS_UPPER76_STEP` |
| `python verify.py upper79` | 核验[上界 79](proofs/upper79/README.md)的前缀、125 组共用证书、79 元低活动数计数及 90 组额外反证。输出供下一步使用的五种排列，完成标志为 `PASS_UPPER79_STEP` |
| `python verify.py coverage` | 重建[延长区间证明](research/coverage/README.md)的 95 个排列与 97 个反证叶，整数核验 958 次标签排除。完成标记为 `PASS_COVERAGE_12_14` |
| `python verify.py lattice` | 复算一般结构稿的表和对照，交叉检查三张前缀表 |
| `python verify.py outer` | 复算[外点整性稿](research/lattice/outer.md)的前置计数、连续段、余数分类和 80 元分支表。完成标记为 `PASS_OUTER_ARITHMETIC` |

## 为什么旧输出仍有未决记录

`status` 和 `check` 展示各篇证明在当时处理到的位置。比较不同阶段时，按下表追踪同一批记录。

| 较早的记录 | 后续处理 |
| --- | --- |
| `historical_size81_research.open_roots` 中的 `(4,142,0)` | [上界 80](proofs/upper80/README.md)已覆盖 4,654 个根，`upper80.archived_open_roots` 为空 |
| `upper79` 留下的五种 79 元排列 | [上界 76](proofs/upper76/README.md)排除这五种及 78、77 元的全部情形 |
| `upper75` 留下的两种 75 元排列 | 细分后共三个位置分支，均由[上界 74](proofs/upper74/README.md)排除 |
| `upper74` 留下的三种 74 元排列 | [上界 73](proofs/upper73/README.md)用 364 条新增不等式排除全部七个分支 |
| `size73` 留下的六个 73 元分支 | [上界 72](proofs/upper72/README.md)逐支核对整数证书并排除共同范围内全部 845 个完整候选 |
| `size72` 留下的四个 72 元分支 | [上界 71](proofs/upper71/README.md)以整数证书和两段覆盖反证排除全部四支 |

`archived_upper81` 保存更早的上界 81。默认 JSON 中的 `fresh_upper_bound_arithmetic_replay` 和 `written_reduction_machine_checked` 均为假。前者说明默认检查没有全量重放，后者提示数学归约仍需人工审阅。`check` 先打印这份 JSON，再输出各步实际复算结果。

## 历史快照的单独检查

| 命令 | 检查范围 |
| --- | --- |
| `python verify.py baseline` | 仅显示旧快照的检查结果，供对比历史开放根 |
| `python verify.py rank` | 重放旧快照中末根内的条件秩上界 |

## 按需完整重放

全程重放选 `replay upper71`。它先执行 `replay upper72`，然后重建 72 元归约并排除四支。`replay upper72` 自动从上界 80 的衔接、有限检查和继承的上界 81 验证开始，再按依赖顺序执行结构稿、外点整性、延长区间及上界 79、76、75、74、73、73 元归约和上界 72 的检查。上界 80 的重放需数 GB 可用内存，建议使用 64 位 Python。

| 命令 | 运行条件 | 完成标志 |
| --- | --- | --- |
| `python verify.py replay interface80` | 核对结构算术、模型、目录及旧末根 | `PASS_UPPER80_INTERFACE` |
| `python verify.py replay finite80` | 12 项新增检查，含 84 项负控制，不重算继承部分 | `PASS_UPPER80_FINITE`，回执标明 `PASS_NEW_FINITE_CHECKS_ONLY` |
| `python verify.py replay upper71` | 接续 `replay upper72`，含 72 元归约、四支排除和末段枚举 | `PASS_UPPER71_FULL` |
| `python verify.py replay size72` | 接续 `replay upper72`，再核对 72 元归约 | `PASS_SIZE72_FULL_REDUCTION` |
| `python verify.py replay upper72` | 含上界 80 及继承计算、73 元归约和最终排除 | `PASS_UPPER72_FULL` |
| `python verify.py replay size73` | 上界 73 的长重放及 73 元分类与对称穷举 | `PASS_SIZE73_FULL` |
| `python verify.py replay upper73` | 上界 74 的长重放及 74 元排除 | `PASS_UPPER73_FULL` |
| `python verify.py replay upper74` | 上界 75 的长重放及 75 元排除、74 元归约 | `PASS_UPPER74_FULL` |
| `python verify.py replay upper75` | 上界 76 的长重放及 76、75 元的新增计算 | `PASS_UPPER75_FULL` |
| `python verify.py replay upper76` | 上界 79 的长重放及 79、78、77 元的全部新增计算 | `PASS_UPPER76_FULL` |
| `python verify.py replay upper79` | 上界 80 的长重放、结构稿、覆盖和上界 79 的标准库核验 | `PASS_UPPER79_FULL` |
| `python verify.py replay upper80` | 衔接及含继承部分的完整有限验证 | `PASS_UPPER80_FULL`，最终回执的上界为 80 |
| `python verify.py replay upper81` | Python 标准库，历史普通模式约 21 分钟 | `PASS_COMPLETE_FINITE_REPLAY`，最终回执的上界为 81 |
| `python verify.py replay interval` | Python 与 C++17 编译器 | `PASS 7803 cases, 78820 path pairs, 0 survivors` |
| `python verify.py replay ap10` | Python 与 C++17 编译器 | `FULL REPLAY OK 5419 rows, 239722 path pairs, no survivors` |

除 `ap10` 外各项每次在根目录的 `.work/` 新建独立输出目录，入口打印具体路径。`ap10` 使用临时编译目录，逐行与参考计数对照。两项 C++ 重放可用环境变量 `CXX` 选编译器、`JOBS` 设并发数。建议在 64 位 Linux 上运行。具体要求见[区间说明](research/interval/README.md)和[十个例外点说明](research/ap10/README.md)。

[上界 80 的材料说明](proofs/upper80/README.md)列出输入来源、普通模式的重试记录和本次复查范围。完整重放验证有限系统中的算术。任意实数集到该系统的归约仍需阅读[证明](proofs/README.md)。任何超时、异常、未通过的负面控制或仅重放新增部分的记录均不能代替完整回执。

## 基线与兼容性

`baseline/` 是原提交 df8511579988f89593eb4721cf8ae21693d6dea1 的完整 Git 树。所有旧文件都能通过在原路径前加 `baseline/` 找到。例如旧命令 `python verification/check_status.py` 可以在该目录内照常运行。旧的 26 个 Windows 批处理脚本保留其原有作用。

可在 Git 工作副本中运行以下命令。输出应为 `09005c24a7470c3f267fe14d1b7157e1ee74e20e`。它证明已提交的基线树与源快照一致。工作区改动另用 `git status --short -- baseline` 和默认检查确认。

```sh
git rev-parse HEAD:baseline
```

修改文稿时，把新结论与其验证依据放在独立目录，标明适用范围。若需修正已固定的证明，先记录具体位置和影响，再建立新版本的来源清单，避免使历史证书失去可重放性。
