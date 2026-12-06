# Size81: physical core witnesses and complete source counts

The established global range remains **71 <= N <= 81**. The only open
original finite root is `(4,142,0)`; structural adoption is also incomplete.
This note records new necessary constraints and discovery diagnostics. A
numerical MIP infeasibility or timeout is not an accepted proof certificate.

## Recovery and non-repetition

The workspace was pruned between sessions. The research branch was restored
at `9921295eae68f7220478a1a50c72a1768126e8be`. The immutable frontier SHA256 is
`8b045665ee3bc1bdcccbb2741c0be0c35d62d57392fb5da39c3215947fe0da27`.
Only saved bytes were extracted; no old search or old arithmetic replay ran.

The conversation had observed completion of all four canonical-minimizer
cases, both complementary source-guard cases, and all49 initial fringe-count
LP children. They remained open. Their later uncommitted files were lost;
these completed jobs remain excluded from further discovery, rather than
being rerun to reconstruct files. The later known-target record had passed
its independent replay, but its bytes are unavailable. The last outcomes
of the extended joint tree and the eight-target SMT diagnostic were not
observed and are not inferred. `recovery_ledger.json` records these limits.

## One common core for all truncation quantities

Let `x_1<...<x_r` be positive integers. In reverse order set

    d_q = x_(r-q) - (r-q),  0<=q<r,
    d_q = 0,               q>=r.

Then the `d_q` are nonnegative, integral and nonincreasing, and

    xi=d_0,   tau=sum_q d_q,   x_i=i+d_(r-i).

Conversely these conditions, including zero inactive coordinates, construct
exactly one ordered positive integer core. Thus the same witnesses must
realize its mass, maximum and every truncation; these quantities cannot be
chosen from unrelated cores.

The canonical defect is exactly

    phi = min(r, min_q(q+d_q)).

Append the four source points `R+a,R+b,R+c,R+e`, where `R=r+xi` and
`0<a<b<c<e`. Its canonical defect is

    phi_source=min(phi+4, xi+a+2, xi+b, xi+c-2, xi+e-4).

For positive integer block weight `w`, its weighted defect is

    chi_w=min(w*(r+4), min_q(w*(q+4)+d_q),
              xi+e-4, w+xi+c-3, 2w+xi+b-2, 3w+xi+a-1).

To prove the last identity, split the defining minimization
`min_i(w*(r+4-i)+y_i-i)` into the four appended points and the original
core. Include the empty-prefix candidate `w*(r+4)`. Inactive `q>=r` add
only candidates no smaller than this sentinel, so padding by zero is safe.
The other identities follow from the same index substitution.

`physical_core.py` implements these identities. The new exact controls
checked1286 actual cores,19290 weighted instances,41 sentinel cases and
six malformed inputs. No earlier test suite was rerun.

## A complete count after physically removing L core points

On each side remove its `L` largest core points together with the four
source tails. Let `Q_s,Q_t` be the largest remaining core coefficients,
`M_s,M_t` the source maxima, and `T_s,T_t` the two removed lists. Then

    |2D| <= M_s+M_t+Q_s+Q_t+1
             + sum_v #{(i,j): i<=j, T_v[i]+T_v[j]>M_v+Q_v}.

Indeed every sum involving a remaining core element lies in the central
integer hull `[-M_t-Q_t,M_s+Q_s]`. Every mixed-sign sum of removed elements
also lies there. All sums outside it are same-side pairs from the indicated
removed lists. Counting representations rather than distinct values can
only enlarge the bound. Every part of `2D` is covered exactly as required
for an upper bound; no unproved assertion of interval filling is used.

The physical witnesses make these endpoints affine:

    Q_v = r_v-L+d_(v,L),
    T_v = {r_v-q+d_(v,q):0<=q<L} union {R_v+a_v,R_v+b_v,R_v+c_v,R_v+e_v}.

For the present root, `k^2<=204-42=162`, hence `k<=12`, `r_s>=20`
and `r_t<=44`. The new discovery model uses every `L=1,...,8`; all remaining
cores are nonempty. A binary charged pair may be selected only when its
strict integer threshold holds. The true collection of such pairs is
always a valid selection. Actual-set controls checked1080 capacities on
120 sources;621 successive removal steps strictly improved the bound.

## Compact complete four-sum representation

Use17 groups: the core hull `[-R_t,R_s]`, eight actual source tails, and
eight actual outer points. A four-sum is represented by four slots, each
choosing one group. A core slot ranges through its whole integer interval;
a point slot equals that point. Require the four slot values to sum to
the target. The group indices may be ordered, since permuting summands
does not change the sum.

For any group multiset with `q` core slots, the possible slot sum is exactly
the integer interval with endpoints `centre-q*R_t` and `centre+q*R_s`.
The nested outer/source catalogue and these group multisets are in bijection;
both contain `binom(20,4)=4845` members. The new inventory control checked
this bijection and equality of all affine endpoints. Thus this is precisely
the old complete envelope, with68 binary group choices per new target
instead of4845 component selectors. It asserts membership in an upper cover,
not membership in the actual core sumset.

## Discovery results and their limits

The current discovery model enforces the exact core/source canonical minima
and all common-core upper bounds for weighted defects. It leaves the weighted
minima as relaxations; it does not require equality in every weighted minimum.
The common-core model, exact rank graph, conditional quartet rows and four
saved target covers remain feasible. One discovered point required `K=265`,
while its explicit source had `|2D|=249`; the complete averaged source
capacity also gave249. The source point is a diagnostic countermodel to the
relaxation, not a counterexample to the original subset-sum problem.

The subsequent guarded discovery reused that point and added only violated
complete capacities and distinct actual targets. Its first three stronger
models were feasible. After16 capacity recipes and four new targets, the
fourth solve reached its time limit without an incumbent. This is UNKNOWN.
The stronger compact model retains these recipes/targets and adds the eight
complete physical removed-point count constraints above. It reduced the formulation from21246 to2842 variables, but also reached
its180-second limit without an incumbent (13871 MIP nodes). Its status is
UNKNOWN. Neither numerical bounds nor numerical solver status are accepted
by the exact finite verifier. No solver remains running.

All MIP big-M boxes are discovered numerical bounds and therefore explicitly
remain diagnostic. A future infeasibility must first be reconstructed in
exact arithmetic, with every bound and disjunction licensed. Neither the
original-root count nor the global bound is changed by these diagnostics.

## Where the relaxation loses the subset-sum condition

Let $L>B$ be the two largest elements of an arbitrary finite real set $A$.
Above $L+3B$ there is an exact reduction to two summands,
$$
4A\cap(L+3B,\infty)=(2L+(A+A))\cap(L+3B,\infty).
$$
Every representation in this range uses at least two copies of $L$.
Conversely, adding $2L$ to a two-sum always produces a four-sum.
This tests an entire required interval using the actual elements of $A$.

**The first saved point.** All 648 integer coordinates satisfy their boxes and
all 9,218 model rows. Nevertheless every integer from 2,219 to 2,267 lies in
$V(A)\setminus4A$. The positive elements of the reconstructed set sum to
2,344 and include $1,\ldots,16$. The subset sums of $\{1,\ldots,16\}$ fill $[0,136]$. This follows by adjoining $i$ to
$[0,i(i-1)/2]$ in turn. Omitting subsets with sums from 77 to 125 gives all
49 claimed targets.

Here $L=1002$ and $B=304$, so any such four-sum must contain two copies of
1002. The remaining pair would have to sum to an integer from 215 to 263.
If one element is 1002, its partner ranges from $-787$ to $-739$, strictly
between adjacent elements $-1219$ and $-394$. If one is 304, the required
partner lies in $[-89,-41]$, between $-122$ and $-40$. If one is 159, it
lies in $[56,104]$, between 55 and 107. If neither summand exceeds 107,
their sum is at most 214. These cases exhaust the set.

**A whole range of configurations.** The three gaps just used persist if
the signed core is filled out to the entire integer interval $[-35,44]$.
Call the resulting superset $H$. If each element of another set $A'$ lies
within 6 of some element of $H$, then each four-sum of $A'$ lies within
24 of a four-sum of $H$. Thus $2243\notin4A'$ throughout that range.
For a zero-hole source, this excludes every configuration in the range
whose four positive outer points are integers within 6 of $107,159,304,1002$
respectively and whose positive source mass is at least 695. Indeed the
outer sum is between 1548 and 1596 and the residual needed for 2243 is
between 647 and 695. A zero-hole source realizes each such residual using
only source points. This exclusion places no further restriction on the
individual core points. The open root includes other outer geometries.

**The later guarded point.** The same extremal argument excludes all
integers from 3,166 to 3,185 for the last saved feasible point of the guarded
sequence. Here $L=1407$, $B=447$ and the remaining pair would have to
sum to a value from 352 to 371. With a summand 1407 the required partner
is strictly between $-1450$ and $-449$. With 447 it is strictly between
$-113$ and $-56$. With 258 or 210 it is strictly between 93 and 162.
Every other pair has sum at most $2\cdot162$. These targets are actual
subset sums. The positive mass is 3297, and the present elements
$1,\ldots,11,13,14,15,16,17$ have subset sums filling $[0,141]$.
Omitting a sum from 112 to 131 suffices. This point predates the final
strengthening at which the solver timed out.

The previous audit checked a discrepancy in $K$ and assigned the result of
the original inclusion test as a constant. A discrepancy in an auxiliary
coordinate alone does not determine which four-sums the actual set contains.
The [corrected checker](../verification/upper80/continuation_20261025/check_physical_candidate.py)
reconstructs the model from the committed packet, checks the rounded integer
point against every bound and row, and checks each claimed subset sum and
all possible pair complements directly. It runs without a solver or a
restored working directory.

```sh
python -I -S -B verification/upper80/continuation_20261025/check_physical_candidate.py
```

## Frozen continuation

`data/upper80_physical_frontier_20261025.json.gz` preserves the eight exact
input/log/diagnostic files and a no-repeat ledger. Its SHA256 is
`e041b3e2dab0e636ca58d931e57c3cd24a49591a122f845af9303e2fafd6c789`. Restore it without computation using
`python verification/upper80/continuation_20261025/restore_physical_frontier.py .work/upper80/next81`.
The existing final result files make the three diagnostic entry points skip
completed work. Changing a method requires a new named output and a stated
new mathematical constraint.
