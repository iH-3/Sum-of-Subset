# Size81: the high-kappa unit alternatives

The [endpoint proof, Section 1](upper80_endpoint_reduction.md) now establishes the intrinsic schedules assumed here. Section 3 applies the four contradictions below to the failed small-side inverse branch.

This supplies the unit-ratio and gap-filling argument for the four saved
high-kappa rows. It uses the endpoint and strict-inverse licenses stated
below; it is not a claim of completed structural adoption or of N<=80.
The numerical rows are reused from `lemmas_normal.json`, under
`checks.structure_arithmetic.high_kappa`; that verification was not rerun.

Assume both cores are non-AP and the failed-small-inverse branch has reached
one of the following rows. Each endpoint schedule supplies an intrinsic
integer unit, an interval containing all but its two endpoint hole strips,
and intrinsic hole bounds `H_P,H_Q`.

| a | b | kappa lower bound | H_P | H_Q |
|---:|---:|---:|---:|---:|
|29|35|578|6|6|
|30|34|558|10|8|
|31|33|531|14|12|
|32|32|513|16|16|

Write `U=T_a+a-2`, `V=T_b+b-2` for the non-AP lower bounds on the two
subset-sum cardinalities, and `Omega=646-(32-a)^2`. Before lattice
propagation the budget gives `kappa<=Omega-rho_P-rho_Q<=Omega-f(a)-f(b)`.

If the intrinsic units have irrational ratio, all pairs of subset-sum
values are distinct, giving `kappa=(u-1)*(v-1)>Omega`. Consequently the
ratio is rational; express the two units as relatively prime positive
integers `p,q` in a common finer unit.

For finite sets X,Y, partition X into residue classes modulo the unit of Y.
If c classes are occupied, each class sum has at least its own cardinality
plus `|Y|-1`; different class sums are disjoint. Hence

    kappa >= (c-1)*(|Y|-1).

The endpoint intervals contain at least three consecutive intrinsic
integers. If q>=3, the P interval therefore occupies at least three classes
modulo q; it follows that `kappa>=2*(v-1)>=2*(V-1)>Omega`. Likewise p>=3
is impossible. Thus coprimality leaves only `(p,q)=(1,1),(1,2),(2,1)`.
This argument needs only three interval points, not an unjustified assertion
that every possible residue class occurs.

In the equal-unit case the total available span bounds
`kappa<=h_P+h_Q<=H_P+H_Q`, contradicting its displayed lower bound.

Suppose P has unit2 and Q unit1. Intrinsic holes bound every gap between
successive subset sums of P by `2*(H_P+1)` in the common unit. The saved
strict inequality

    min(U-2*H_P-2,V-2*H_Q-2) > 2*max(H_P,H_Q)+2

makes Q's central interval longer than every such gap. Its translates by
all subset sums of P therefore join. The resulting sumset has a complete
central interval. At the two ends, the translates by0 and by the maximum
of P already cover every value supplied by Q. Thus the remaining total
holes satisfy `z<=h_Q<=H_Q`. Interchanging P,Q gives `z<=H_P` in ratio1:2.
In either case `z<=max(H_P,H_Q)`.

The recorded defect caps are below `T_(a-2)-2` and `T_(b-2)-2`; therefore
neither predecessor can be AP. The retained-predecessor inner comparison
from `upper80_pre_G_dependency_audit_20261024.md` is strictly negative:

    -9-2I+2*max(H_P,H_Q)-2*(f(a-1)+f(b-1)) < 0.

This places the first peeled layer on the common unit. The uniform outer
comparison in that note places the next layer on it. Only after these
steps may the post-lattice overlap inequality be used. It gives

    Omega >= rho+kappa+136-3*z
          >= f(a)+f(b)+threshold-3*max(H_P,H_Q)+136 > Omega,

by the existing four-row arithmetic receipt. Thus the high-kappa branch is
excluded once the intrinsic endpoint schedules have been licensed. The
ordinary repaired branch, AP/no-clipping cases, nonprimitive bridge and
remaining model interfaces still require their separate adoption arguments.
