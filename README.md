# 子集和包含于四重和集

设 $A$ 为有限实数集，$V(A)$ 为所有子集和组成的集合，包括空和。若每个子集和都能写成四个 $A$ 中元素的和，允许重复，最大基数 $N$ 是多少？

$$
V(A)\subseteq A+A+A+A,\qquad \boxed{71\le N\le79}.
$$

**精确值未知。** 71 来自下方的显式构造。[一般上界 79 的证明](proofs/upper79/proof.pdf)承接上界 80，排除全部 80 元可行集。第 1 至 7 页给出这一步的计算机辅助证明。

**79 元尚余五种排列。** 若有 79 元解，两侧活动普通平移的总数只能是 13 或 14。第 8 至 11 页进一步排除了 95 种排列中的 90 种。[未解清单](RESEARCH_STATUS.md)给出余下五种的编码、适用界和下一步。

| 阅读目的 | 入口 |
| --- | --- |
| 查最新证明和计算 | [上界 79](proofs/upper79/README.md) · [两种基数共用的整数证书](proofs/upper79/cert.json) · [79 元的排除与未解记录](proofs/upper79/low.json) · [复算结果](proofs/upper79/result.txt) |
| 核对前置引理 | [内部整数格](research/lattice/README.md) · [外点整性](research/lattice/outer.md) · [延长区间与活动数下界](research/coverage/README.md) |
| 追溯原上界 | [证明顺序与勘误](proofs/README.md) · [上界 80](proofs/upper80/general.pdf) · [一般归约正文](proofs/upper80/general/proof.md) |
| 复核或继续研究 | [验证手册](VERIFY.md) · [79 元未解分支](RESEARCH_STATUS.md) · [一般结构与两个特例](research/README.md) |

## 一个达到 71 的集合

取 $A=([-31,31]\cap\mathbb Z)\cup\{\pm93,\pm155,\pm217,\pm713\}$。其子集和恰为从 $-1674$ 到 $1674$ 的全部整数。[构造证书](baseline/data/construction71.json)给出全部 3,349 个四项表示。

## 如何核对

在仓库根目录使用 Python 3.10+。下列命令仅需标准库。第一条核对构造与历史回执，第二条复核上界 79 的新增部分，第三条一并核对前置结构稿与仓库数据。

```sh
python verify.py
python verify.py upper79
python verify.py check
```

完整有限重放需显式运行 `python verify.py replay upper79`。程序不检查自然语言证明中每个引理的适用性。[测试](tests/)覆盖入口、表格、历史数据和异常处理。

## 旧文件位置

[baseline/](baseline/) 保留[原提交 df85115](https://github.com/iH-3/Sum-of-Subset/tree/df8511579988f89593eb4721cf8ae21693d6dea1)的完整文件树。查找旧文件时在原路径前加 `baseline/`，运行旧命令则先进入该目录。历史文稿及其中的研究进度按原样保存，项目当前结论见本页。
