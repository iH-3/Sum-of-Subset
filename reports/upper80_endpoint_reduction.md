# Endpoint schedules and the failed small-side inverse test at size 81

In the size-81 reduction, write the 65-element signed core as
$E=P\cup\{0\}\cup(-Q)$, with $a=|P|\le b=|Q|$ and $a+b=64$.
This note proves the intrinsic endpoint conclusion used by the 74 saved
schedules. For two non-progression supports with $9\le a\le32$ and a
failed inverse test on the smaller-rank side, it establishes the common
unit and the two peeling inequalities. It also supplies the contradiction
when the smaller side is nonprimitive on that unit, and in the four
exceptional high-$\kappa$ branches.

## 1. From a defect cap to an interval on a primitive unit

Let $X_m$ consist of the $m$ smallest generators of a positive real set
$X=X_r$. Write $A_m=\operatorname{FS}(X_m)$, $T_m=m(m+1)/2$,
$\mu_m=|A_m|-1-T_m$, and $\rho_m=\mu_m+2-2\Delta_0(X_m)$,
where $\Delta_0$ counts generators whose doubles have no representation
by two distinct elements of $X_m\cup\{0\}$. Put
$y_m=|A_m|-|A_{m-1}|-m$. The prefix lemmas give $y_m\ge0$,
$\rho_m\ge\rho_{m-1}+y_m-2$, and, for $m\ge4$, $y_m=0$ forces
$X_m$ to be a multiple of $[1,m]$. We use $\rho_m\ge0$ for $m\ge14$
and $\rho_m\ge m-5$ when $m\ge17$ and $A_m$ is not an arithmetic
progression. All intervals below in a specified unit contain lattice points.
[Prefix and small-increment lemmas](upper86_complete_20261005.tex) ·
[Universal defect floor](upper103_from115_20261014.tex) ·
[Non-progression floor](upper81_complete_20261021.tex)

Suppose $A_r$ is not a progression and $\rho_r\le R$. A saved row gives
$B=R+1$, $18\le L\le r$, and integers $2\le\beta_i\le H/2$ for
$L\le i\le r$. Every saved $\beta_i$ is at most 20 and $i\ge\beta_i+5$.
The three numerical premises are

$$
\begin{aligned}
B&\le T_i+i-5\beta_i-r-7 &&(L\le i\le r),\\
B&\le L-6+\sum_{i=L}^r(\beta_i-1),\\
B&\le T_t-t-2+\sum_{i=t+2}^r(\beta_i-1) &&(L-1\le t<r).
\end{aligned}
$$

**Claim.** There is a unit in which $X$ consists of integers of gcd one.
Writing $S=\sum X$ in this unit, $A_r$ contains $[H+1,S-H-1]$ and
has at most $H$ missing points in $[0,S]$.

If none of $A_{L-1},\ldots,A_r$ is a progression, start from
$\rho_{L-1}\ge L-6$. If all $y_i\ge\beta_i+1$ thereafter, the second
premise gives $\rho_r\ge B$. Otherwise suppose the last progression in
this range is $A_t$. Its translate upon adding the next generator is
disjoint from $A_t$, since overlapping translates of a finite progression
by a multiple of its step still form a progression, and a translate by
any other displacement cannot intersect it. Hence
$y_{t+1}=|A_t|-(t+1)=T_t-t+\mu_t$ and $\rho_{t+1}\ge T_t-t-2$.
If every later increment exceeds its threshold, the third premise gives
the same contradiction, also when its sum is empty. Thus there is an
$i\ge L$ after which all supports, including $A_i$, are non-progressions
and $1\le y_i\le\beta_i$.

Write $\beta=\beta_i$. The small-increment inverse lemma puts $X_i$ on a
unit in which it is $[1,i+d]$ with $d\le\beta$ deletions. Its gcd is one,
since $i>(i+d)/2$. The density theorem gives all integers in
$[2\beta+1,S_i-2\beta-1]$, with at most $\beta$ holes at each end,
where $S_m$ denotes the mass of a prefix in this unit.
[Dense interval and late-jump lemmas](upper80_progress_20261023.tex)

Induct on $m\ge i$. With $x$ the next generator, an off-lattice $x$ gives
a disjoint translate and $y_{m+1}\ge T_m-m$. All later increments are
at least one and $\rho_m\ge m-5$, so $\rho_r\ge T_m+m-r-6\ge B$.
For an integer $x\ge S_m-4\beta$, counting translated points above
$S_m$ gives at least $S_m-5\beta$ new points. Indeed for
$x<S_m-2\beta$ their preimages miss the lower hole strip, for
$S_m-2\beta\le x\le S_m$ they meet at most $2\beta$ holes, and for
$x>S_m$ the whole translate is new. The recurrence now gives
$\rho_r\ge T_m+m-r-7-5\beta\ge B$ by the first numerical premise
at $i$ and monotonicity in $m$. The remaining possibility is an integer
$x\le S_m-4\beta-1$. The central interval and its translate then join.
Every low hole after adjoining $x$ was already a low hole, and complement
symmetry gives the same high-end bound. This proves the claim.
[74 numerical witnesses](../results/2026-10-24/upper80_research/lemmas_normal.json) ·
[Arithmetic checks](../verification/upper80/endpoint_schedule.py)

## 2. A direct common-unit and diameter argument

Let $U=\operatorname{FS}(P)$ and $V=\operatorname{FS}(Q)$ be
non-progression supports, with cardinalities $u,v$. Their sum and
$\operatorname{FS}(E)$ differ by a translate, since $-V=V-\max V$.
Put $\kappa=|U+V|-u-v+1$, $I=(32-a)^2$ and $\Omega=646-I$.
Write $f(r)$ for the non-progression defect floor from the size-81
arithmetic. Stability gives $\mu_P\ge a-3$ and $\mu_Q\ge b-3$, so
$u\ge U_0=T_a+a-2$ and $v\ge V_0=T_b+b-2$.

The failed test is $\kappa\ge u-2$. The pre-lattice budget
$\rho_P+\rho_Q+\kappa\le\Omega$ gives
$\rho_Q\le R=\Omega-f(a)-T_a+1-(a-3)$. Section 1 therefore applies to
$Q$ and gives $H\le32$. Put $K_0=\Omega-f(a)-f(b)$. In rows
$a=29,30,31,32$ first set aside $\kappa\ge V_0-4H-5$, leaving
$K_0=\min(K_0,V_0-4H-6)$ in the ordinary range. In all ordinary rows
$\kappa\le K_0<V_0-4H-5$ and $H<U_0-2$.
[Rank-by-rank inequalities](../verification/upper80/structure_arithmetic.py)

Work in the primitive unit of $Q$. If $U$ meets $s$ distinct cosets of
the integers, then $|U+V|\ge u+s(v-1)$. This follows by applying the
ordered-set sum bound in each coset. Since $\kappa<v-1$, $s=1$, and
$0\in U$ places $U$ on this unit. Write $h_P,h_Q$ for the holes of
the two supports in their integer hulls and $z$ for the holes of $U+V$.
For the central interval $J=[H+1,\max V-H-1]$ its length in lattice
points is $\ell=v+h_Q-2H-2\ge v-2H-2$.

Between successive elements of $U$ let $g_i$ be the number of missing
integers. Counting each new part as the translates of $J$ are added in
increasing order gives

$$
|U+J|=u+\ell-1+\sum_i\min(g_i,\ell-1),\qquad
\sum_i\min(g_i,\ell-1)\le\kappa+v-\ell\le K_0+2H+2<\ell-1.
$$

All these translates join. The end translates $0+V$ and $\max U+V$
cover the two remaining end strips except for at most $h_Q$ holes in
total. Thus $z\le h_Q\le H$, and the hull identity
$z=h_P+h_Q-\kappa$ gives $h_P\le\kappa$. Also $h_Q\le H\le32<
U_0-2\le\kappa$, so $z\le h_P$. This proves the simultaneous hole
bounds and the common-diameter estimate
$\max(\operatorname{diam} U,\operatorname{diam} V)\le u+v-3$:
use $h_P\le\kappa<v-2$ and $h_Q<u-2$.

For the first peeling, retain the predecessor terms in the maximum-removal
identity. The upper bound for $|\operatorname{FS}(D_1)|-2|\operatorname{FS}(E)|$
is $-9-2I+\rho-\mu+2z-2J_0$, with $J_0$ the sum of predecessor defects
and predecessor hole counts. Each maximum is a diagonal defect, so
$\rho\le\mu$. For $a\le27$ the upper bound is at most
$-9-2I+2H+16\mathbf1_{a\le14}<0$ since only the smaller predecessor
can have negative defect, bounded below by $-8$. For $a\ge28$, the
saved $K_0+1-T_a<T_{a-2}$ bounds $\mu_P$; the saved
$R<T_{b-2}-2$ bounds $\rho_Q$. A final transition from a progression
to a non-progression would give respectively $\mu_P\ge T_{a-2}$ or
$\rho_Q\ge T_{b-2}-2$, by the disjoint-translate calculation in Section 1.
Thus $J_0\ge f(a-1)+f(b-1)$, and the checked upper bound with $z\le H$
is negative again. The outer comparison is at most $-113-2I$.
An off-unit addition in either peeling would double the preceding support.
Both peeled layers therefore stay on the common unit. The same strict
inequalities force the extreme translated supports in each layer to
intersect, licensing $w\le4z$ and the overlap budget
$\Omega\ge\rho_P+\rho_Q+c+\kappa+136-3z$. Here $w$ counts holes in
$\operatorname{FS}(D)$ and $c$ is the outer covering slack.
[Predecessor and outer comparisons](upper80_pre_G_dependency_audit_20261024.md) ·
[Two peelings and hole propagation](upper103_from115_20261014.tex) ·
[Sharp four-extreme bound, $2|D|-10$](upper86_complete_20261005.tex)

## 3. Terminal cases

**Four exceptional rows.** For $a=29,30,31,32$ the exceptional thresholds
are respectively $578,558,531,513$. The budget now bounds both defects.
Section 1 supplies endpoint bounds $(6,6),(10,8),(14,12),(16,16)$ on the
two intrinsic units. Three consecutive support points and the coset count
force a unit ratio $1,2$ or $1/2$. Equal units give $\kappa\le H_P+H_Q$.
For unequal units the finer side's central interval bridges each gap of
the doubled side, so $z\le H_{\rm finer}$. Both predecessors are
non-progressions by their defect caps. After the two strict peeling
comparisons the overlap budget gives
$f(a)+f(b)+\kappa+136-3z>\Omega$ in each row.
[Unit ratios, strict comparisons, and the four inequalities](upper80_high_kappa_units_20261025.md)

**Ordinary case with nonprimitive $P$.** Let $d=\gcd P>1$ on the unit of
$Q$. Primitivity of $Q$ gives at least two classes of $V$ modulo $d$.
The coset count with the roles interchanged gives
$\kappa\ge u-1\ge T_a+a-3$. For each $0\le z\le H$ use the applicable
hole-profile lower bound $r_Q(z)$ on the primitive side $Q$, since
$h_Q\ge z$. For thresholds not exceeding $z$, the table takes the
maximum of their defect floors and $f(b)$. The overlap inequality gives

$$
c\le\Omega-f(a)-r_Q(z)-(T_a+a-3)-136+3z.
$$

The table yields $c\le98$, with $c\ge73$ possible only at
$17\le a\le24$ and $z\le6$. Independently $w\le4H\le128$. Were all
eighteen ordinary source hulls retained, $w\ge2|D|+8=154$. Thus at
least one is empty. With $c=73j+\delta$ where $18-j$ ordinary hulls are retained and
$\delta\ge0$, this forces $c\ge73$, hence $j=1$, $\delta\le25$ and
$w\le4z\le24$. The source excess satisfies
$\tau+I+\delta\le496-73j+w$, hence $\tau\le447$. Each side's truncation
parameter $\phi_v$ costs at least $T_{\phi_v}$ in excess. If
$\phi_s+\phi_t\ge42$, this costs at least $2T_{21}=462$.
Consequently $F=65-\phi_s-\phi_t\ge24$; the span of 73 distinct
source integers is at least 72. The $j=1$ low-slack check uses only
$w\le32$, $F\ge24$, span at least 72, and $\delta\le110$. Each leading translate hits because its full capacity is $|D+D|\ge145>\delta$. The fractional-part catalogue has no partially integral pattern at $j=1$ or $2$. Its hole
row bounds the sum of the two oriented hole counts; it imposes no parity
or equality of those counts. All 22 patterns contradict those bounds.
[Profile and capacity table](../verification/upper80/structure_arithmetic.py) ·
[Hole bound for eighteen retained hulls](upper82_complete_20261019.tex) ·
[Small-slack interface and source budget](../verification/upper80/research_checkpoint.md) ·
[Exact forest checks](../verification/upper80/low_slack.py) · [Integral and fractional-part catalogues](../verification/upper80/model.py)

The ordinary primitive case can use the resulting unit and hole bounds
in the subsequent size-81 reduction. The [progression-support proof](upper80_progression_reduction.md) treats the arithmetic-progression cases. The coverage of the final model domains requires additional arguments.
