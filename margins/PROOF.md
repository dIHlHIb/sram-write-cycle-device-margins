# How far may the certified currents move?

All decimals denote rationals. Time, voltage, current, charge, capacitance, conductance and resistance are measured in ps, V, mA, fC, fF, mS and kΩ. In particular 20 Ω enters the tests as 0.020. Labels such as L4 and T2p are the rows of [results/margins.csv](results/margins.csv). References to capacity, resistive and delay are to those folders of the companion package sram-hold-charge-certificate. AI-produced, no human review.

## Where the inputs come from

Nothing here evaluates a transistor. The files in [data](data) use the companion read bounds. See [companion versions](../MODEL.md#companion-versions) for the exact commits and the independent requirements of the optional write rebuild.

* `ports.csv`, `levels.csv` and `coverage.txt` match `capacity/evidence/` in the accompanying exact-output edition byte for byte. At public commit `d030f5aa277a5667130d6452ace1d21b3d824654` the first two files agree but `coverage.txt` has rounded displays. Use the bundled full-precision file for this calculation. [tolerances.py](tolerances.py) pins their digests. The 46 intervals come from its outward-rounded interval program, run on the PTM card.
* `residual.csv` restates bounds that its two-tap probe (resistive/src/probe.cpp, function `experiment`) asserts before it reports success. The charge bounds are printed there in units of 10⁻⁹ fC. The current bound at the clip is the contrapositive of its last assertion: on every record where the access current of a low on [0.70,0.85] V can exceed 0.769066387 mA, the potential P is at most 0.660347221, so P ≥ 0.6604 forces a current of at most 0.769066387 mA.

A full rerun of those two programs is described in the companion package. It needs the card.

## The protocol behind each row of the table

The first time is the earliest observation S after release, the second the shortest precharge P. A selected word line is in [0.98,1] V from 10 ps through any D ≥ S and off by D+4 ps. Offsets are fixed within ±30 mV. Disturbance is at most 0.05 fC per storage node and 0.10 fC per line, at its head only, in every sliding 10 ps. The observer draws no current. The cap is per line and holds during evaluation. Precharge is at least 40 mS.

* **L, M, D4, D8, X5, X9.** One equipotential line, 64 cells, 90–110 fF external. The clamp supplies its full cap at b ≤ 0.85, at least 40 µA at b ≤ 0.99, at most 60 µA at b ≥ 0.89 and sinks at least 40 µA at b ≥ 1.01. X5 and X9 allow every policy with the cap.
* **T0.** Two taps joined by 0 < R ≤ 20 Ω, 1–36 cells per tap, the load match of resistive/PROOF §1 and the same clamp requirements at the head. **D0** has 32 cells and 50 fF at each tap instead.
* **T1d, T1p, T2p.** The same two taps with the clamp law clip(5(1−b),−0.05,0.05) + clip((M−0.05)(0.89−b)/0.04,0,M−0.05), M the cap, followed by one fixed delay or one first-order pole. **D1d, D2p** have 32 cells and 55 fF at each tap and M = 3.45. A pole starts every evaluation within ±0.05 mA. Precharge has no delay and disconnects the filter at once.
* **X4far.** 32+32 cells, 45 fF per half, 160 Ω, all four selected cells at the far tap.

## What is being widened

Take the multirow column in capacity/PROOF §§1–3, with its fixed offsets, continuous controls, observation tolerance, charge law, 32 storage faces, inverse and existence conditions, and all persistent sliding absolute noise budgets. For each line use the exported interval for each applicable quantity. Include both raw drains and *joint* current supports on each stated domain. The support named load bounds I−a F_L−b F_H, where z'=F+u in signed storage coordinates. Analogous lower supports are signal on the plateau and fast on the sustained adverse slice. For the clipped potential, require the drain bound on the set P≥0.6604, P=0.514 z_L+0.166 z_H. This set is defined by charge alone. Reusing a list of records selected by a test on the old current could miss a newly high current. On an empty set there is no extra constraint.

For a fraction w≥0 replace [l,h] by [l−w|l|, h+w|h|], simultaneously, without independence assumptions. Apply this operation before adding any history or line-noise cost. Leave the shunt, driver currents, charges, storage enclosures, joint coefficients and controls unchanged. For w≤1 a positive lower bound stays nonnegative. This is a contract for the line theorem. It does not imply that independent errors of w times each transistor current obey it. Even cancellation inside a support could be destroyed by those errors. The storage inequalities from the atlas are separate premises. No tolerance for independent errors of single transistor terminals is claimed here.

## Reading an exact limit

Every row refers to a stated sufficient test. Intersect its inequalities A−wB>0 or ≥0. At a passing origin the limiting fraction is the smallest A/B for B>0. If any limiting comparison is strict, there is a supremum only. Some bounds discard a favorable slope or use a common worst-case magnitude. A larger w may pass a different comparison. None of these radii determines an onset of physical failure.

**Equality in the source condition.** The table retains the strict source rating of capacity/PROOF §4. There is also a small mathematical strengthening. For L4, L8, M5, M9, D4 and D8 the only strict equality at the reported exact fraction is the source rate. The same lumped charge argument works at equality. On the last suffix the duration term cancels exactly and the transient budget is still strictly smaller than the available charge. Hence those line guarantees extend to the exact endpoint if one relaxes this rating check to ≥. Likewise in FILTERS.md the lower proof explicitly handles μ=0. The T1d, T1p, D2p and D1d checks all pass at their exact endpoint after this single relaxation. Do not extend this reasoning to a zero adverse deficit, a contact with zero inward drift, the instantaneous pair comparison or the limiting long-pole chord.

## Lumped 64-cell line

Use the original 90–110 fF external shunt, release from within 3 mV, plateau starting at 10 and ending at any D≥S, fall by D+4, and precharge g≥40 for at least P. For total k selected, n=64−k idle, pay 2n A_i for idle source movement with A_i the maximum ready excursion times the maximum magnitude of source cross-slope. Define A_r similarly for recovering rows. Let c,C be the evaluation slope extremes 90+n d_min and 110+n d_max for idle drain slopes. For a support with nonnegative coefficients let Z=a span z_L+b span z_H. The storage balance and partition into complete 10 ps windows and a remainder give a rate cost 0.005(a+b) and a one-time cost Z+0.05(a+b). An idle or H ceiling has no storage cost.

Run capacity/PROOF §§4–6 at every count, including both signs at return. On the last suffix below V−0.15, require supply above the maximum load rate including idle and 0.01 head noise. Require 0.14c above the sum of support and selected drain spans, 0.10 and idle cost. On a mixed top count one H replaces a low rate on each line. Lower counts remain unrestricted. On a rise above V+0.01 pay all reverse currents against the sink, with 0.08c for endpoints. The H test uses the keeper below V−0.01, with 0.02c covering plateau H maximum minus the H minimum at V−0.01 per selected H and the fixed costs. For the L test retain one low. From the last V−0.11 crossing on plateau, require its direct floor to exceed the other reverse currents plus 0.07, and 0.04c to cover endpoint costs B (selected Q upper minus plateau minimum above V−0.07, plus fixed costs). For an earlier crossing or no crossing use the signal support for S−10, pay the opposing rate for S, subtract the one-time support cost and B, and pay any negative pre-plateau low floor for 10. Require the result to exceed 0.073C with positive slope thereafter. This is the same last-visit argument, allowing negative floors.

For return add k times the recovering drain slopes to c,C to get c0,C1. Put λ=G/C1, M the total absolute off current, A=n A_i+k A_r. Exclude a 10 mV outward excursion from either evaluation guard using 0.09G>M+0.01 and 0.01c0>0.10+2A. The integrating-factor estimate from the charge at rail sources requires

    0.29 C1 exp(−λP) + 2A + M/λ + 0.10/(1−exp(−10λ)) < 0.003 c0.

Each exp(−x) is bounded above by the reciprocal of the degree-24 positive Taylor sum for exp(x). The same bound works for every later precharge endpoint. Storage is ready by 16. No history resets at phase changes.

## Adverse patterns

Use the original unanimous offsets and full-drive pattern, with −0.005 signed storage injections and either 0.01 head withdrawal across the full line or zero for a remote cut. Assume guarding through D to obtain the fast restriction at 26. Let j be the widened sustained floor and i the widened idle floor. For k lows, n idle and external shunt C in the cut, set

    L = k(j+0.005(a+b))+ni+withdrawal
    B = 0.40(C+n d_max)+2n A_i+k(span Q_L+Z).

The plus sign is due to the chosen injection. A closed guard would require (D−26)(L−M)≤B by summing charge balances, with M the policy cap on the whole line or 0.40/R at the remote tap. Test strict contradiction for the stated deadline. A missed guard does not imply a lost bit.

## Two-tap instantaneous test

Use the two-tap model and the persistent histories of resistive/PROOF §§1–5. The history A of any input is the running excess of its absolute integral over the long-term rate (0.005 per storage node or 0.01 per head), reflected at zero. It stays in [0,10 rate], is absolutely continuous, and A'≥|input|−rate almost everywhere. Use one sign at a time, x=σ(b−V), with σ=−1 for drop. Let H include the external shunt, idle drains at their own source rails and 0.820 b per selected terminal. Write h for the signed reference as a function of x. Extend h with its secant bounds for comparisons outside the chart. Require c≤slope≤min(γc,C) at both taps, with c in the tested interval and 0<R≤Rmax.

For any local comparison write Y as σ times total physical charge plus the correspondingly signed storage potential, less the persistent histories weighted by absolute coefficients, and translate by a constant so that h(x)−B≤Y≤h(x). Let y=Y−h(T). Suppose that on a neighborhood of each active contact x_i≥T_i,

    y_i' ≤ D_i − (x_i−x_j)/R,          D_0+D_1 < 0.

Start at or below both references. Use

    d=γ(B_0+B_1)/2,  w=[R(D_1−D_0)+(B_0−B_1)/c]/2,  T_1=T_0+w.

Keep y_0,y_1 and their sum below d. At a sum contact both terms are nonnegative, so the wire cancels and the sum decreases. At a singleton contact the other term is nonpositive. Secants bound the outward wire current from below by D_i−(D_0+D_1)/2. In either case integrate on a short left neighborhood to exclude the contact. The signed voltage is below T_i+(d+B_i)/c. At observation a smaller endpoint width can replace the last B_i alone. The comparison allows any number of crossings and continuous word lines without derivatives.

Use total idle width 2N A_i per tap for at most N attached rows, with 0.10 added at the head. Rates use k selected and N−k idle per tap. Upper bounds are padded by nonnegative rates. Add 0.01 at the head plus the signed clamp allowance.

* For a drop on a low, use ψ=min(P,0.6604) with the joint load on the linear part and raw I on the clipped part. Charge 0.0034 for history rate. At a kink the derivative of P vanishes almost everywhere on the level set. The potential plus weighted histories is at least −o, where o=0.514 K_3+0.166 K_2 by the negative-axis storage faces using zero-based indices. Use −lower(z)−0.05 to bound each K. The added cost including o is nonnegative and at most 0.6604+0.034+o. Hence W is the larger of the H residual span and the L residual span plus this cost. Here the residual is q=Q−0.820 b. The H ceiling is checked against the low allowance. Set the smaller reference to 0.15001. Use the minimum full drive at the head.
* For a rise use the larger raw width and reverse-current ceilings. The smaller reference is 0.01001 with a guaranteed sink. For H alone use the full H width, raw H ceiling, guaranteed keeper and T_0=max(0.01001,0.0045−w). At observation use the plateau upper minus the same full lower.
* With a low, from 10 ps use the larger plateau width for either terminal. Pay generic reverse current on all selected terminals and add the full signal credit to one low on its actual tap. This subtracts the signal rate after its history cost and adds its burst to the width. Use +0.06 maximum supply. Move T_0 from 0.071 to −0.106 by S, then hold. Add C times the speed to both rates throughout. The start must clear 0.052 on both taps, already an upper bound on rise. At a head contact the boost is absent under the instantaneous envelope. The head test is T_0+(d+B_0)/c<−0.07 at and after S.
* For return use the off references, bounds B=2[(N−4)A_i+4A_r] at the remote tap and B+0.10 at the head for the four-row test. Bound absolute tap current by J=(N−4)I_idle+4 I_rec. Use u=(2J+0.01001)/40+0.00001 as a minimum head reference. Restoration even 10 µV inward gives D=(−J−0.00001,J). First keep either guard by setting T_0 at the corresponding evaluation bound (above u) and paying both errors. Then set T_0=u+v and T_1=u+w+(1+18R)v for v=0.30 exp(−0.16 t). Replacing D by D+(−18v,18v) preserves its sum and gives the required w shift. Motion is covered since 0.16C+18<40 and 0.16C(1+18R)<18. Test both return bounds with the Taylor upper estimate at P, decreasing thereafter.

The static program checks every nonempty placement and both possible credit locations. The terms are affine or maxima of affine forms in (1/c,R), so the four corners suffice including the limit R=0. Directional changes of w under widening use the same chosen rate ceilings on both taps. A favorable change in an individual inequality may be discarded. Static and filtered comparisons concern the ordinary guard, 30 and 70 mV discrimination, and launch tolerance. A sharper intermediate voltage printed in an earlier proof need not persist.

## If the storage current supports also move

A stronger interface test enlarges the intervals for every **signed face projection** p·F in the storage audit as well as all the line rates. The former intervals apply on exactly the same stored contacts, with the same storage charges. In particular the extra assumption is on the signed sum for each face. It is fulfilled by a common positive gain per cell at each instant applied to all its device currents, including the access drain. For example, the modified load support is then that gain times the original load support. It is generally invalid for separate gains on each device terminal. DC signs must also be retained if using the DC start.

Let s≥0 be the decrease of a particular face level per ps, A=0.005+s, and d the phase's lower bound on inward slack. Its old upper drift endpoint is ≤−A−d. After widening by w≤1 the endpoint is ≤−(1−w)(A+d). At the original speed the test is

    d − w(d+0.005+s) > 0.

Use the maximum level speed in each recovery step, allowing the worst slack anywhere in that step. The 32 face normals have unit one-norm. Use the checked binary64 levels read back as exact rationals. The phases used only by the adverse inputs are not covered. For each phase round the exact binary64 minimum to the nearest eight significant digits and subtract one unit of the last place. Check the result against the exact minimum. This assumes the successful interval run. The margins are read from [data/coverage.txt](data/coverage.txt) and the levels from [data/levels.csv](data/levels.csv), both from the exact-output edition identified above.

At the original speed **303872688275429785600/11437080046450937500981 percent** is the strict limit of this phase summary for positive reads. The third recovery step limits it. Take the smaller of this and the line limit of the case at hand. Exactness is for this specified summary, which can lose the pairing of a contact's slack with its speed. In particular this does not optimize the storage levels. Merely retaining a guard proof on the line leaves this test unpaid.

Even with the original contact pairing, the old drift audit has too little room for 5% enlargement. At one original contact the minimum slack is at most 0.000034547 mA. The upper endpoint of the interval for p·F plus A is within 10⁻¹⁰ mA of that final rounded residual. This allowance covers the last additions of threshold and speed, including the interval formation of 0.05/10 and the difference of levels. All these operands are below 4 in absolute value, using the original levels, one-norm and small final residual. Under binary64 outward rounding even 100 units of 2⁻⁴⁹ cost less than this allowance. Moving that endpoint 5% towards zero makes the residual at least

    0.05·0.005 − 0.95(0.000034547+10⁻¹⁰) > 0.000217 mA.

This rejects the unchanged contact inequality. It does not prove a realizable outward trajectory.

**A conditional repair for a common current gain.** Lengthen the 16 one-ps recovery steps to 1/(1−w) ps each. Then the speed cost scales with 1−w and the inequality becomes d−w(d+0.005)>0. The strict limit for this summary is 138185300/201381853 percent. If, in addition, the storage budget per sliding 10 ps can be reduced to 0.05(1−w) fC, the slack becomes (1−w)d on every face, including the stationary selected and ready phases. Use histories reflected at the lower rate throughout, retaining the larger original charge widths. The kept tiles, contact lists and recovery port ranges remain valid, and the original line comparisons may use their old history costs. At 10% this needs 0.045 fC per node and 160/9 ps for readiness, within every positive redesign's precharge duration. Line noise remains 0.10 fC. No unchanged adverse deadline follows from stretching the fast steps. This extra noise trade is unnecessary if the original storage certificate is independently retained.
