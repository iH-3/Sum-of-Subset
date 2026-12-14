# 验证手册

[项目首页](README.md) · [报告与所据版本](reports/README.md) · [证明依赖](proofs/README.md)

所有下列命令均从新仓库根目录运行。日常检查只需 Python 3.10+ 标准库。Windows 双击根目录的 `verify_windows.bat` 执行默认检查，也可在命令行用它替代 `python verify.py`。Linux 和 macOS 可将 `python` 换成 `python3`。

## 先用已有回执

| 命令 | 检查范围 |
| --- | --- |
| `python verify.py` 或 `python verify.py status` | 核对全部 3,349 条构造表示、两级来源、主目录及回执摘要 |
| `python verify.py check` | 在默认检查上增加上界 79、76、75 和 74 的计算、三份前置文稿的复算、勘误算术、两项特例的包哈希、参数清单及两个旧候选的原问题检验 |
| `python verify.py upper74` | 核验[上界 74](proofs/upper74/README.md)。`PASS_UPPER74_STEP` 表示 75 元余下三支已排除，`PASS_SIZE74_REDUCTION` 表示另已核对 74 元的 962 种排列及三条未决记录 |
| `python verify.py upper75` | 核验[上界 75](proofs/upper75/README.md)，含 76 元的全部 470 种排列、75 元的 468 个排除及余下三种位置的满区间条件。末尾为 `PASS_UPPER75_STEP` |
| `python verify.py upper76` | 核验[三次降界](proofs/upper76/README.md)，包括 79 元剩余五种排列、78 与 77 元的前缀和全部整数反证。依次输出 `PASS_UPPER78_STEP`、`PASS_UPPER77_STEP`、`PASS_UPPER76_STEP` |
| `python verify.py upper79` | 核验[上界 79 新稿](proofs/upper79/README.md)的前缀、125 组共用证书、79 元低活动数计数及 90 组额外反证。输出供下一步使用的五种排列，完成标志为 `PASS_UPPER79_STEP` |
| `python verify.py coverage` | 重建[延长区间证明](research/coverage/README.md)的 95 个排列与 97 个反证叶，整数核验 958 次标签排除。完成标记为 `PASS_COVERAGE_12_14` |
| `python verify.py lattice` | 复算一般结构稿的表和对照，交叉检查三张前缀表 |
| `python verify.py outer` | 复算[外点整性稿](research/lattice/outer.md)的前置计数、连续段、余数分类和 80 元分支表。完成标记为 `PASS_OUTER_ARITHMETIC` |
| `python verify.py baseline` | 仅显示旧快照的检查结果，供对比历史开放根 |
| `python verify.py candidates` | 仅从基线还原两个旧候选，核对文件哈希、元素和缺失值统计 |
| `python verify.py rank` | 重放旧快照中末根内的条件秩上界 |
| `python verify.py set -1/2 0 1/2` | 精确计算所给有理数集的子集和及四重和，输出首个漏值与漏值数 |
| `python verify.py test` | 运行入口、链接、基线和错误处理的回归测试，并独立核对[中期报告的分表](tests/test_interim_20261214.py) |

默认 JSON 中，`written_bounds` 是书面结论 $71\le N\le74$，`upper74` 列出当前证明及三种必要排列的质量超额上限，`upper75` 列出前稿传入的两种排列，`upper76` 记录此前的三次降界，`upper79` 标明传给下一步的五种排列，`upper80` 是已归档的 4,654 根覆盖，`archived_upper81` 是前一上界。`historical_size81_research` 的一根开放记录只反映旧版。`fresh_upper_bound_arithmetic_replay` 和 `written_reduction_machine_checked` 都为假，默认检查只比对历史材料，不执行新增的算术。请配合[归约正文](proofs/upper80/general/proof.md)使用。

检查指定集合时，退出码 0 表示满足包含关系，1 表示给定集合违反包含关系，2 表示输入错误或检查未完成。元素须互异。有理数写成分数字符串。子集和超过默认的一百万个状态会中止，不能据此排除该集合。需要从 JSON 读取或修改限制时，使用 [check_set.py](baseline/verification/check_set.py)。

## 按需完整重放

按所需范围选择一条命令。`upper74` 在 `upper75` 的完整重放之后核验 75 元排除和 74 元归约。`upper75` 先完整重放 `upper76`，再核对 76 元排除和 75 元归约。`upper76` 先调用 `upper79`，再复核上界 76 的三次降界。`upper79` 先调用 `upper80`，再核对结构稿、外点整性、活动数 12 至 14 和上界 79 新稿。`upper80` 自身含衔接、新增有限检查和上界 81 的验证。选择 `upper74` 后无需再逐级执行。上界 80 的重放需数 GB 可用内存，建议使用 64 位 Python。

| 命令 | 运行条件 | 完成标志 |
| --- | --- | --- |
| `python verify.py replay interface80` | 核对结构算术、模型、目录及旧末根 | `PASS_UPPER80_INTERFACE` |
| `python verify.py replay finite80` | 12 项新增检查，含 84 项负控制，不重算继承部分 | `PASS_UPPER80_FINITE`，回执标明 `PASS_NEW_FINITE_CHECKS_ONLY` |
| `python verify.py replay upper74` | 上界 75 的长重放及本稿全部新增计算 | `PASS_UPPER74_FULL` |
| `python verify.py replay upper75` | 上界 76 的长重放及 76、75 元的新增计算 | `PASS_UPPER75_FULL` |
| `python verify.py replay upper76` | 上界 79 的长重放及 79、78、77 元的全部新增计算 | `PASS_UPPER76_FULL` |
| `python verify.py replay upper79` | 上界 80 的长重放、结构稿、覆盖和上界 79 的标准库核验 | `PASS_UPPER79_FULL` |
| `python verify.py replay upper80` | 衔接及含继承部分的完整有限验证 | `PASS_UPPER80_FULL`，最终回执的上界为 80 |
| `python verify.py replay upper81` | Python 标准库；历史普通模式约 21 分钟 | `PASS_COMPLETE_FINITE_REPLAY`，最终回执的上界为 81 |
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
