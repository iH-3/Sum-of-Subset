# 子集和包含于四重和集

设 $A$ 为有限实数集，$V(A)$ 为所有子集和组成的集合，包括空和。若每个子集和都能写成四个 $A$ 中元素的和，允许重复，最大基数 $N$ 是多少？

$$
V(A)\subseteq A+A+A+A,\qquad \boxed{71\le N\le74}.
$$

**精确值未知。** [最新证明](proofs/upper74/proof.pdf)排除了 75 元的最后三个分支。若有 74 元解，归一化后它的子集和必须填满从全部负项和到全部正项和的整数区间。962 种排列中已排除 959 种，余下三种见[当前研究问题](RESEARCH_STATUS.md)。

| 阅读目的 | 入口 |
| --- | --- |
| 核对上界 74 | [9 页证明](proofs/upper74/proof.pdf) · [源码](proofs/upper74/proof.tex) · [整数证书索引](proofs/upper74/README.md) · [复算结果](proofs/upper74/result.txt) |
| 从 76 到 75 | [11 页证明](proofs/upper75/proof.pdf) · [源码](proofs/upper75/proof.tex) · [整数证书索引](proofs/upper75/README.md) · [复算结果](proofs/upper75/result.txt) |
| 从 79 到 76 | [15 页证明](proofs/upper76/proof.pdf) · [源码](proofs/upper76/proof.tex) · [程序与整数证书](proofs/upper76/README.md) · [复算结果](proofs/upper76/result.txt) |
| 查前置引理 | [内部整数格](research/lattice/README.md) · [外点整性](research/lattice/outer.md) · [延长区间](research/coverage/README.md) |
| 追溯原上界 | [证明顺序与勘误](proofs/README.md) · [上界 79](proofs/upper79/README.md) · [上界 80](proofs/upper80/general.pdf) |
| 复核或继续研究 | [验证手册](VERIFY.md) · [74 元的三种排列](RESEARCH_STATUS.md) · [一般结构与两个特例](research/README.md) |

## 一个达到 71 的集合

取 $A=([-31,31]\cap\mathbb Z)\cup\{\pm93,\pm155,\pm217,\pm713\}$。其子集和恰为从 $-1674$ 到 $1674$ 的全部整数。[构造证书](baseline/data/construction71.json)给出全部 3,349 个四项表示。

## 如何核对

在仓库根目录使用 Python 3.10+。下列命令仅需标准库。第一条核对构造与历史回执，第二条复核 75 元排除和 74 元归约，第三条一并核对前置结构稿与仓库数据。

```sh
python verify.py
python verify.py upper74
python verify.py check
```

完整有限重放需显式运行 `python verify.py replay upper74`。程序不检查自然语言证明中每个引理的适用性。[测试](tests/)覆盖入口、表格、历史数据和异常处理。

## 旧文件位置

[baseline/](baseline/) 保留[原提交 df85115](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1)的完整文件树。查找旧文件时在原路径前加 `baseline/`，运行旧命令则先进入该目录。历史文稿及其中的研究进度按原样保存，项目当前结论见本页。
