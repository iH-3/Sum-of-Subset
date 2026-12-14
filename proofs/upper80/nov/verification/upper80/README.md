# 大小 81 的完整排除：上界 80

对应报告：`reports/upper80_complete_20261101.pdf` 和同名 `.tex`。
基线提交：`c0f638e626151f3d8c45dc3e0275d69e494b93f0`。

在仓库根目录或独立验证包根目录运行（Python 3.10+）：

```sh
python -I -S -B verification/upper80/check.py --output results/local_upper80.json
python -I -S -B -O verification/upper80/check.py --output results/local_upper80_O.json
```

两次运行应顺序进行，或使用不同的解压目录。Windows 可运行本目录的
`run_windows.bat`。程序只使用 Python 标准库，无需网络、求解器或第三方依赖。

完整入口包含继承上界 81 的全部有限依赖，以及本次的有限引理、结构算术、
参数化、例外目录、主目录、几何回归和正负控制。只有全部通过才报告
`PASS_COMPLETE_FINITE_REPLAY` 和上界 80。`--new-only` 跳过继承上界，
只报告 `PASS_NEW_FINITE_CHECKS_ONLY`，不报告新上界。两种模式的
`finite_digest` 应一致；运行时间和时间戳不计入数学摘要。

| 覆盖项 | 个数 |
| --- | ---: |
| 主目录统一参数根 | 4654 |
| 被覆盖的实际参数根 | 140874 |
| 初始反证根 | 4298 |
| 基础几何追踪根 | 338 |
| 高级追踪根 | 18 |
| 主目录直接终端反证 | 7332 |
| 平衡反射引理调用 | 6 |
| 例外入口直接反证 | 88 |
| 高级树互补二分 | 2684 |
| 高级追踪步骤及终端 | 272948 |

所有根均闭合。高级根的 2702 个终端含 6 个反射调用，不能把它们全部称作直接反证。
反射仅在已证明平衡秩 k=0 时调用；源 `advanced_alpha_source.json.gz`
的解压字节 SHA-256 为
`6f90491826501332853b331529193fa1b72a841f5df37d30d1f12b669eff62a2`。
每次运行独立重放该源，并禁止循环引用。

`data/upper80_sources.json` 固定全部程序、数据、报告和继承依赖。
证书的引用摘要按解压后的原始字节计算；同名压缩和未压缩文件同时存在时拒绝歧义。
浮点求解器仅用于探索；最终每条必要行、每个非负乘数和严格反证余量均由整数或
有理数重建核对。控制检查覆盖遗漏根、缺少互补支、错误乘数、未许可次序、
伪造点身份、截失反推和反射引用等错误，并含新接口的合法条件样例。

实际集合适用性、无界归纳和外部定理条件由完整报告及 `STRUCTURAL_PROOF.md`
承担。有限 PASS 不能单独替代这些论证，也不是形式化证明助手认证。
`tail_forest` 是另行证明和回归检查的可选规则，最终证书没有调用它。

## 密度归纳依赖

新增 beta=10 基例是秩 13、最大元恰为 23 的全部 646646 个集合。
删除最大元后，若实际缺额至多 9，使用已继承的有界密度定理
（0≤beta≤9，r≥beta+3）；否则使用 beta=10 的秩归纳。
因此无须把最大元小于 23 的集合重复列入新基例。
旧定理的完整归纳见
`verification/upper84/audit/verification_program/foundations/proof/dense_holes_direct_defects.tex`，
其全部 227239 个边界基例随继承上界完整重放。

## 新有限引理的数学说明

1. The bounded density theorem extends to beta = 10. For r >= 13 and
   max(X) = r + 10, FS(X) has at most ten lower holes, all in [1,20], and
   their reflected upper holes. All 646,646 boundary sets at r=13 were
   checked. The induction removes the maximum, applies the retained smaller
   beta theorem or induction, and joins the central intervals because
   T_(r-1) >= r+5*10+1 for r>=14. Thus this is an unbounded-r theorem,
   not a sample of larger ranks.

2. The first-pass S-5*beta bridge is incorporated into synchronous profiles.
   A profile proves the stronger endpoint representation, not just a bound
   on the number of holes. Its proof constructs the endpoint support at a
   small-increment prefix and propagates it through every later coefficient.
   There are witnesses for all 24 failed-small-inverse directions a=9..32,
   b=64-a. The resulting radii are in `endpoint_profiles.json`.

3. The retained H15 finite lemma says that a dense prefix of rank i=14..38,
   with actual deficit at most 9 and at least 15 holes, has rho >= 8i-44.
   Hence its mu is also at least 8i-44. In a profile with mu_r <= C, the
   possibility of such a prefix is excluded whenever

   `8i-44 + (r-i) + sum(old_tail_lower_bounds) > C`.

   If the prefix instead has at most 14 holes, the endpoint bridge preserves
   them and contradicts the final high-hole hypothesis. This permits extra
   synchronous upgrades at beta=8,9. All upper budgets use the OLD vector.
   The 140 profiles for h=15,17,21,49 and r=15..49 contain 8,999 uses of
   this additional rule. For a+b=64, their paired (mu,rho) floors are
   (413,289), (443,319), (508,384), (532,408).

4. For primitive positive integer X, 18 <= r <= 38, h(X) >= 5 implies

   `mu(X) >= 3r-11` and `rho(X) >= 3r-25`.

   The dense-prefix ingredient is verified for 14 <= j <= 38 and actual
   deficit q<=9. Enumerate deletions below 2q, retaining those with at least
   three lower holes; put every remaining deletion as high as possible to
   minimize mass. There are 207,861 low patterns and 72,752 retained ones.
   The odd-pivot lemma gives delta_0 <= q+2 (q+1 for odd maximum). An
   independent Boolean-DP enumeration reproduces the minima.

   To pass to arbitrary primitive X, take the last j>=14 with y_j<=9.
   If there is none, the retained global floors and increments >=10 give
   both claimed bounds. Otherwise later y_i>=10. Under the respective
   contradictory assumptions, every later increment is bounded by

   `10j-7r-2` (mu argument), or `8j-5r-16` (rho argument).

   These exclude a first off-scale coefficient by comparison with T_(j-1),
   and exclude an endpoint break by comparison with T_m-45. The minimum
   bridge margin in the checked range is 33. A prefix with >=5 holes pays
   the dense lower bound and later increments finish the contradiction;
   a prefix with <=4 holes retains that property to the end.

