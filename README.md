# 子集和包含于四重和集

设 $A$ 为有限实数集，$V(A)$ 为所有子集和组成的集合，包括空和。若每个子集和都能写成四个 $A$ 中元素的和，允许重复，最大基数 $N$ 是多少？

$$
V(A)\subseteq A+A+A+A,\qquad \boxed{71\le N\le80}.
$$

**精确值未知。** 71 来自显式构造。计算机辅助上界 80 采用先前的上界 81、12 月的一般归约与 11 月的有限证书。旧仓库的开放根已在这套证书中闭合。

**80 元情形只剩四个活动数。** 在两个方向上，普通平移与本侧正目标区间相交就计一次，按标签合计为 $p$。[最新证明](research/coverage/proof.pdf)排除 $p=12,13,14$。结合[前稿](research/lattice/outer.md)，任何 80 元可行集必须满足 $15\le p\le18$。对 72 至 81 元含零可行集，最外八点与内部集合已有共同的整数单位。

| 阅读目的 | 入口 |
| --- | --- |
| 检查上下界 | [证明顺序与勘误](proofs/README.md) · [一般上界 PDF](proofs/upper80/general.pdf) · [在线正文](proofs/upper80/general/proof.md) |
| 复核计算 | [验证手册](VERIFY.md) · [证书来源与末根](proofs/upper80/README.md) · [上界 80 的有限重放回执](proofs/upper80/finite-replay.json) |
| 继续处理 72 至 80 元 | [当前问题](RESEARCH_STATUS.md) · [结构引理 PDF](research/lattice/proof.pdf) · [半径与质量表](research/lattice/README.md) · [两个等差特例](research/README.md) |
| 审阅 80 元的新排除 | [延长目标区间](research/coverage/README.md) · [整数证书](research/coverage/cert.json) · [复核结果](research/coverage/result.txt) |
| 核对整数化与前提 | [外点整性 PDF](research/lattice/outer.pdf) · [前置分支表](research/lattice/outer.md) · [算术结果](research/lattice/outer.txt) |

## 一个达到 71 的集合

取 $A=([-31,31]\cap\mathbb Z)\cup\{\pm93,\pm155,\pm217,\pm713\}$。其子集和恰为从 $-1674$ 到 $1674$ 的全部整数。[构造证书](baseline/data/construction71.json)给出全部 3,349 个四项表示。

## 如何核对

在仓库根目录使用 Python 3.10+。下列命令仅需标准库。第一条核对构造与历史回执，第二条复核最新的三个排除，第三条核对全部结构稿与仓库数据。

```sh
python verify.py
python verify.py coverage
python verify.py check
```

完整有限重放需显式运行 `python verify.py replay upper80`。程序不检查自然语言证明中每个引理的适用性。[测试](tests/)覆盖入口、表格、历史数据和异常处理。

## 旧文件位置

[baseline/](baseline/) 保留[原提交 df85115](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1)的完整文件树。查找旧文件时在原路径前加 `baseline/`，运行旧命令则先进入该目录。历史文稿及其中的研究进度按原样保存，项目当前结论见本页。
