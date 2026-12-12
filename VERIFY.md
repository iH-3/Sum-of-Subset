# 验证手册

所有下列命令均从新仓库根目录运行。日常检查只需 Python 3.10+ 标准库。Windows 双击根目录的 `verify_windows.bat` 执行默认检查，也可在命令行用它替代 `python verify.py`。Linux 和 macOS 可将 `python` 换成 `python3`。

## 先用已有回执

| 命令 | 检查范围 |
| --- | --- |
| `python verify.py` 或 `python verify.py status` | 核对 71 元构造的每个表示、上界 81 的来源与历史摘要，重建大小 81 的开放根 |
| `python verify.py check` | 在默认检查上增加勘误算术、两项特例的包哈希、参数清单及两个旧候选的原问题检验 |
| `python verify.py candidates` | 仅从基线还原两个旧候选，核对文件哈希、元素和缺失值统计 |
| `python verify.py rank` | 单独重放开放根内的秩上界证书 |
| `python verify.py set -1/2 0 1/2` | 精确计算所给有理数集的子集和及四重和，输出首个漏值与漏值数 |
| `python verify.py test` | 运行入口、链接、基线和错误处理的回归测试 |

默认 JSON 中，`archived_upper81` 指已有上界；`size81_research` 指尝试排除 81 元集的研究。两个字段分别来自不同的有限系统。默认检查不启动完整证书重放，成功也不代表未闭合根已消失。

检查指定集合时，退出码 0 表示满足包含关系，1 表示给定集合违反包含关系，2 表示输入错误或检查未完成。元素须互异。有理数写成分数字符串。子集和超过默认的一百万个状态会中止，不能据此排除该集合。需要从 JSON 读取或修改限制时，使用 [check_set.py](baseline/verification/check_set.py)。

## 按需完整重放

以下三个任务相互独立。按要复核的结论选择，避免重新运行无关计算。

| 命令 | 运行条件 | 完成标志 |
| --- | --- | --- |
| `python verify.py replay upper81` | Python 标准库；历史普通模式约 21 分钟 | `PASS_COMPLETE_FINITE_REPLAY`，最终回执的上界为 81 |
| `python verify.py replay interval` | Python 与 C++17 编译器 | `PASS 7803 cases, 78820 path pairs, 0 survivors` |
| `python verify.py replay ap10` | Python 与 C++17 编译器 | `FULL REPLAY OK 5419 rows, 239722 path pairs, no survivors` |

前两项每次在根目录的 `.work/` 新建独立输出目录，入口打印具体路径。第三项使用临时编译目录，逐行与参考计数对照。两项 C++ 重放可用环境变量 `CXX` 选编译器、`JOBS` 设并发数。建议在 64 位 Linux 上运行。具体要求见[区间说明](research/interval/README.md)和[十个例外点说明](research/ap10/README.md)。

完整重放验证有限系统中的算术。任意实数集到该系统的归约仍需阅读[证明](proofs/README.md)。任何超时、异常、未通过的负面控制或仅重放新增部分的记录均不能代替完整回执。

## 基线与兼容性

`baseline/` 是原提交 df8511579988f89593eb4721cf8ae21693d6dea1 的完整 Git 树。所有旧文件都能通过在原路径前加 `baseline/` 找到。例如旧命令 `python verification/check_status.py` 可以在该目录内照常运行。旧的 26 个 Windows 批处理脚本保留其原有作用。

可在 Git 工作副本中运行以下命令。输出应为 `09005c24a7470c3f267fe14d1b7157e1ee74e20e`。它证明已提交的基线树与源快照一致。工作区改动另用 `git status --short -- baseline` 和默认检查确认。

```sh
git rev-parse HEAD:baseline
```

修改文稿时，把新结论与其验证依据放在独立目录，标明适用范围。若需修正已固定的证明，先记录具体位置和影响，再建立新版本的来源清单，避免使历史证书失去可重放性。
