# Arithmetic-progression supports at size 81

**Proposition.** Suppose the signed core has ranks $a+b=64$, $9\le a\le b$, and at least one side has arithmetic-progression subset-sum support. In every surviving configuration the two core sides lie on a common unit, both are individually primitive, and the subset sums of both the 65-element core and the 73-element source fill their entire integer hulls on that unit. All other cases contradict the size-81 budget or the existing low-slack certificates. Ranks 7 and 8 have their separate boundary proof. [Boundary ranks and reflection](upper80_small_rank_interface_20261024.md)

Write $T_r=r(r+1)/2$, $I=(32-a)^2$, and $\Omega=646-I$. Use the intrinsic endpoint theorem and the two peeling comparisons proved in the [companion note](upper80_endpoint_reduction.md). On a common core unit, $z$ counts the holes of its subset-sum support. A negative inner comparison and the uniform negative outer comparison put the whole source on that unit, give $w\le4z$ for its holes, and license
$\rho_P+\rho_Q+c+\kappa+136-3z\le\Omega$. The oriented rank inequalities used below can be checked directly with [verify_ap_units.py](../verification/upper80/verify_ap_units.py).

## One progression support

Let the progression side have rank $r$ and support $U$ of length $m+1$, so $m\ge T_r$. The other side has rank $t=64-r$ and non-progression support $V$, with $v=|V|\ge T_t+t-2$. Put $p_0=-8,-2,0$ for $r\le12$, $r=13$, $r\ge14$, respectively. These are universal defect floors, valid also for a progression support. The non-progression floor is $f(t)$. Thus $\kappa\le K_0=\Omega-p_0-f(t)$.

Partition $V$ into $s$ classes modulo the step of $U$. The ordered sum inequality separately in each class gives $\kappa\ge(s-1)m$; the check $K_0<3T_r$ gives $s\le3$. The residues of $V$ form the subset sums of the generator residues. If their final stabilizer is trivial, adjoining each nonzero residue increases the size: any period acquired along the way would remain a period through every later sum. Thus there are at most two generators off the progression lattice. In the case of one such generator, the other $t-1$ generators and their translate are disjoint, giving $\mu_V\ge T_{t-2}$. In the case of two and trivial stabilizer the three classes contain copies of the support on the remaining $t-2$ generators, giving $|V|\ge3(1+T_{t-2})$. Since $\rho_V\ge\mu_V+2-2t$, the checked inequalities

$$
T_r+T_{t-2}+2-2t+p_0>\Omega,\qquad
3T_{t-2}-T_t+4-2t+p_0>\Omega
$$

exclude these cases whenever $K_0\ge T_r$. A nontrivial stabilizer of a two- or three-element set is the whole set of residues, since the group order divides $s$ and the set contains zero. It is the unique subgroup of that order on the circle. Thus, when $s>1$, take the step of $U$ as $s$ units; $V$ lies in the integers and occupies every class modulo $s$. For $s=1$ take the step itself as one unit.

**How a gap pays for an endpoint bound.** When $s=1$, list the points of $V$ in order. If successive points differ by $g+1$, the addition of $[0,m]$ charges $\min(g,m)$ to $\kappa$. A gap surviving the addition would therefore give $\kappa\ge m$. For $s>1$ the same lower bound already follows from the classes. In either case the defect cap $\rho_V\le\Omega-p_0-T_r$ licenses an endpoint row for $V$. Its integer unit is intrinsic by primitivity. In the chosen unit that intrinsic step equals $d=\gcd(V)$, as the nonzero generators and their subset sums have the same gcd. Also $\gcd(d,s)=1$ because all classes occur. Conversely $U$ meets $\min(d,m+1)$ classes modulo $d$, so

$$
\kappa\ge(\min(d,m+1)-1)(v-1).
$$

The check gives $d\le D_0=1+\lfloor K_0/(T_t+t-3)\rfloor\le2$, with $m+1>D_0$. If $H$ is the endpoint bound, successive values of $V$ differ by at most $d(H+1)$. Every applicable rank satisfies $D_0(H+1)\le m+1$. Consequently $s=1$ can never leave a gap in $U+V$, including when the intrinsic step of $V$ exceeds one. This proves the single-class assertion without a hypothesis about the location of a gap.

**Three classes.** Here $\kappa\ge2T_r$ restricts $r$ to $10,\ldots,22$. The reverse residue bound gives $d=1$. Use the stronger defect cap $\Omega-p_0-2T_r$ for its endpoint radius $H_3\le10$. The central interval of $V$ has at least three points, so its translates by $U=3[0,m]$ join; the end copies of $V$ give $z\le H_3$. The inner bound is at most $-9-2I+2H_3+16\mathbf1_{r\le14}<0$ since at most one predecessor has negative defect. After both peelings the bound $p_0+f(t)+2T_r+136-3H_3>\Omega$ is a contradiction.

**Two classes.** Now $s=2$ and $d=1$, since $d$ is odd and at most two. The endpoint bound on $V$ is on this very unit. In either parity, a gap of $g$ missing same-parity points uses $g$ of its at most $H$ holes. Since $H<m$, adding $U=2[0,m]$ fills every such gap in its parity. The central interval also bridges the step two of $U$, so $z\le H$.

If the progression is on the larger-rank side, only $(r,t)=(33,31),(34,30)$ can reach $\kappa\ge m$; the radii are 14 and 8. The defect cap on $V$ is below $T_{t-2}-2$, so its predecessor is a non-progression. Thus $-9-2I+2H-2f(t-1)<0$ licenses the inner peeling. After both peelings, $w\le4H<154$ forces $j\ge1$ by the bound for eighteen retained ordinary hulls (Section 3 of the companion note). The even generators on the progression side already contribute at least $T_r$ in mass excess above the distinct-integer minimum. The source budget gives $T_r+I\le423+4H$, contradicted in both rows.

For $r\le t$, let $W$ be the least odd generator on the side with support $V$, let $n$ be the number of odd generators there, and let $S$ be its mass. If $n=1$, separation by parity gives the one-generator contradiction above. For $n\ge2$, after adjoining $U$ each parity is a complete step-two progression. Their minima are 0 and $W$; their maxima are obtained by complementing those minima in $S+2m$. Counting both gives $|U+V|=S+2m-W+2$ and hence $z=W-1$. In particular

$$
\mu_V+\kappa = S+m+1-W-T_t
\ge T_r+1+(t-n)(t-n+1)+nW+n(n-1)-W-T_t.
$$

The even generators cost at least $2+4+\cdots+2(t-n)$, and consecutive distinct odd generators differ by at least two. The defect budget bounds the left side by $\Omega-p_0+2t-2$. Each lower bound increases with $W$ since $n-1>0$. Checking the first excluded odd value in each row gives $W\le21$, $z\le20$.

For the inner peeling use $z\le\min(H,W-1)$, the negative-defect allowance of 16 for $r\le14$, and the non-progression predecessor floor $f(t-1)$ whenever the cap on $\rho_V$ is below $T_{t-2}-2$. These are exactly the strict inner comparisons checked by the verifier. Both layers are now integral. The core support contains $[z,S+2m-z]$ up to translation; its two possible hole strips are complementary. Every added source magnitude is at most $t+655+4z-I$. Indeed its magnitude is $r_v+\xi_v+e_v$ with $\xi_v\le\tau$, and the one-sided deletion bound is $e_v\le655-73j+w-I-\tau-\delta$. For $|D|=73$ this last bound follows by substituting $\Theta=73j-342-w+I+\tau+\delta$ in $e_v\le4|D|+21-\Theta$. The extra 21 follows from $25-U_1+b_v\le21$, where $U_1$ is the sum of the two smallest offsets on each side. [One-sided deletion calculation](upper83_tail_20261019.tex) · [Sharp source estimates](upper83_progress_20261019.tex)

The central interval length exceeds every added magnitude, by the checked $2T_r+T_t-2z>t+655+4z-I$. Hence it joins its translate at each of the eight additions. Only the low-end holes and their reflections can survive, so $w\le z$. In fact each new lower hole belongs to the old low-end strip, and complement symmetry gives the count at the other end. This reasoning works for a negative addition after translating the new support by the magnitude of that addition.

Now $w\le20$ excludes $j=0$. The post-lattice budget gives
$c\le\Omega-p_0-f(t)-T_r-136+3z<219$, leaving $j=1,2$. The excess $\tau$ exceeds or equals $T_r+f(t)$, using the even progression side and $\tau_V\ge\mu_V\ge\rho_V$. From $\tau+I+\delta\le496-73j+w$ the rank checks give $\delta\le110$ for $j=1$, $\delta\le40$ for $j=2$, and $\tau\le443<462$. As in Section 3 of the companion note this licenses $F\ge24$. The 22 and 66 exact low-slack pattern contradictions now apply. [Archived low-slack verifier](../verification/upper80/low_slack.py)

## Two progression supports

If the steps are incommensurable, all pairs of support values have distinct sums, giving $\kappa\ge T_a T_b>\Omega+8$. Otherwise take coprime steps $p,q$ for the smaller- and larger-rank sides and write the two supports as $p[0,m],q[0,n]$, with $m\ge T_a$, $n\ge T_b$. Residue counting in both directions gives $\kappa\le\Omega+8\le654$ and

$$
\kappa\ge (\min(q,m+1)-1)n,\qquad
\kappa\ge (\min(p,n+1)-1)m.
$$

Since $n\ge528$ and $m\ge45$, one has $q\le2$ and $p\le15$. If $q=1$, the $[0,n]$ translates join and $z=0$. If $q=2$, $p$ is odd. The translates with the same parity join because $n\ge p$. The two minima are 0 and $p$, so the same parity count as above gives $z=p-1$ and $\kappa=n+(p-1)(m-1)$. If $p\ge3$, the rank inequality $T_b+2(T_a-1)>654$ contradicts the budget. The remaining $p=1$ gives $z=0$.

## All surviving one-class cases

In every case with $z=0$ just obtained, the core support is a full interval on a common integer unit. The inner bound is at most $-9-2I+16\mathbf1_{a\le14}<0$. The uniform outer comparison and $w\le4z$ give $w=0$. If either side has gcd at least two on this unit, its mass excess is at least $T_a$. Over all $9\le a\le32$, the minimum of $I+T_a$ is 352. Since $w=0$ excludes $j=0$, the source budget gives $j=1$, $\delta\le423-352=71$ and $\tau\le423$. Once more $F\ge24$ and the 22 one-empty-unit certificates give a contradiction. Thus both sides are primitive and the source support is the full integer interval, as claimed. The classification supplies an input to the zero-hole reduction. The remaining finite root still requires a contradiction.
