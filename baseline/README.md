# 子集和包含于四重和集

设 $N$ 是满足 $\operatorname{FS}(A)\subseteq A+A+A+A$ 的有限实数集 $A$ 的最大基数。左边包括空集和 $0$，右边恰取四项，允许重复。

**仓库现有证明给出 $71\le N\le81$。精确值仍未知。** 下界由一个具体集合达到。上界的最后一步承接 $N\le82$，通过排除所有 82 元集合得到 $N\le81$。

| 要查什么 | 从哪里读 |
| --- | --- |
| 71 元构造 | [构造与区间覆盖证明，第 2 节](reports/research_report.pdf) · [3,349 个四项表示](data/construction71.json) |
| 上界 81 的证明 | [最后一步 PDF](reports/upper81_complete_20261021.pdf) · [TeX](reports/upper81_complete_20261021.tex) · [前一步的上界 82](reports/upper82_complete_20261019.pdf) |
| 上界 81 的计算依据 | [验证说明](verification/upper81/README.md) · [证书](data/upper81_certificates.json.gz) · [完整运行记录](results/2026-10-21/upper81/README.md) |
| 尝试推进到 80 | [尚缺的数学论证及对应文件](RESEARCH_STATUS.md) · [大小 81 的有限模型和断点](verification/upper80/README.md) |

构造为 $A=([-31,31]\cap\mathbb Z)\cup\{\pm93,\pm155,\pm217,\pm713\}$。它的子集和恰好遍历 $-1674$ 至 $1674$ 的所有整数，每个都有四项表示。

## 如何核验

从仓库根目录使用 Python 3.10 或更高版本。以下入口只依赖标准库。

**日常核对。** 下列命令实际检查 71 元构造的每个表示，核对上界 81 的源文件和历史运行摘要，再按根编号从上界 80 的研究记录重建未闭合清单。它复用已有回执，无需运行搜索。

```sh
python -I -S -B verification/check_status.py
```

**独立重放上界 81 的有限证书。** 需要重新检查每条反证时，运行完整入口。主结果写入指定文件，各阶段的明细写入同目录。历史普通模式运行约用 21 分钟，结束标记为 `PASS_COMPLETE_FINITE_REPLAY`。任意实数集到有限系统的归约见证明正文。

```sh
python -I -S -B verification/upper81/check.py --output .work/upper81.json
```

Windows 也可双击 [run_windows.bat](verification/upper81/run_windows.bat)。单独核对构造或检验自己给定的整数、有理数集合，可运行以下命令。

```sh
python verification/check_set.py --certificate data/construction71.json
python verification/check_set.py --elements -1 0 1
```

按阶段保留的[证明稿](reports/)、[验证程序](verification/)和[计算记录](results/)均可逐项查阅。早期界、勘误和各阶段命令见[整理前的完整索引](https://github.com/iH-3/Sum-of-Subset/blob/0620c0edc2b776556ea27297c29d99e927cb200a/README.md)。
