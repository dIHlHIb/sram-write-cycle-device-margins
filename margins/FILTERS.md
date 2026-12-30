# A clamp with memory: fixed delay or first-order pole

This is the paper proof behind rows T1d, T1p, T2p, D2p and D1d of [results/margins.csv](results/margins.csv). At w=0 it is also the proof of the two pole guarantees themselves, which no other public package contains. It uses the inverse-voltage arguments and compensated crossing of delay/PROOF in the companion package. Apart from those references the pole argument is self-contained. Some passages also treat convex mixtures of delays and exponentials. **No result is claimed for mixtures** and those passages can be skipped, like modes 2 and 3 of response.cpp. The arithmetic is in [filters.py](filters.py) and [response.cpp](response.cpp). The changes below allow different current intervals. The assumptions and units of PROOF.md apply. Use the same evaluation controller and switch to the same undelayed precharge. Write f=0.15, small command clip(5(V−b),−0.05,0.05), boost clip(B(V−0.11−b)/0.04,0,B), B=M−0.05. The sum is C(b) with cap M. Filter the current after the clips. Split the initial current of a first-order pole entirely onto the small branch, within ±0.05, on every launch. A fixed delay or other convolution uses small command prehistory within ±0.05 and zero boost. Precharge disconnects the filter. There is no claim for an uninitialized filter, changing time constant during evaluation or a sensing load.

## Normalization and two gaps

For a common slope lower bound c multiply time and all charges by λ=70/c. Thus currents and voltages stay unchanged and slope bounds become [70,70γ]. Scale history widths, elapsed filter constants and lag limits by at most 70/c_min. For elapsed time guaranteed by the schedule use at least 70/C_max. In these coordinates write ρ=70R, at most 1.4. Let H_i be the extended increasing reference curve, P_i total physical charge and e_i^−,e_i^+ the residual endpoints. Define the inverse voltages by

    H_i(ℓ_i) = P_i − e_i^+ − A_i,     H_i(U_i) = P_i − e_i^− + A_i.

Here A_i is the head history or zero at the remote tap. Then ℓ_i≤b_i≤U_i. Each one-sided difference times 70 costs at most b or c₁ (head or remote width), including one history. These inverses are absolutely continuous. The actual voltages need only be continuous. For drops write x=V−b, h(x)=−H(V−x), R_i=−H_i(U_i). The compensated Y_i subtracts from R_i the nonnegative low costs in PROOF.md. In particular h_i(x_i)−W_i≤Y_i≤R_i≤h_i(x_i) including histories in W_i. Its upper rate at x_i≥f uses the larger of the clipped and linear loads. Use k selected at the head and pad the remote count to m=4−k in monotone upper bounds only. Let i(n), i_low(n), l(n) bound draw with n selected and N−n idle, respectively raw everywhere, raw at x≥f, and adjusted at x≥f. Let r be a nonnegative reverse-current ceiling per selected terminal. The drop rate for the head includes 0.01−p+w and the remote rate includes −w, where w=(b_0−b_1)/R. On the high-drop region the sum S=Y_0+Y_1 satisfies S'≤e−μ with e=M−p and μ=M−0.01−l(k)−l(m).

For a ρ-box [l,h] (physical ρ>0), put

    G(a,b)=max(0.63,h(γ max(a,b)+min(a,b))/(1+γ))
    D=G(M+0.01+kr,i(m)),    E=G(mr,i(k)+0.06).

Then 70(ℓ_0−U_1)≤D and 70(ℓ_1−U_0)≤E. At entry each error costs 0.0045. On an excursion of the difference above its bound the outgoing current is at least the difference divided by ρ. The inverse slope multipliers are in [1/γ,1]. The largest weighted average of the two forcing bounds is at most G/h. This proves nonincrease. Adding b+c₁ gives upper bounds on the corresponding actual voltage differences times 70.

**Tightening only at the proposed exit.** Suppose one tap reaches the test drop d>f. Write A for the sending bound of the other tap, I for the raw receiving rate at x≥f including local disturbance and worst opposing delivery, and D₀ for the ordinary gap bound. Replace D₀ by D_s=G(A,I) plus a remainder. While the corresponding inverse gap z exceeds D_s and the receiving drop is ≥f,

    z' ≤ −2(z−D_s)/(γh),       R_receiver' ≤ I−D_s/h.

If z ends above D_s the suffix must start at the last crossing of f, since it cannot have increased through D_s. Over it R_receiver must gain at least 70(d−f) minus the receiving raw width. When the right side of the second inequality is nonpositive this is impossible. Otherwise dividing that required gain by I−D_s/h gives a lower time bound t. The remainder is at most (D₀−D_s) exp(−2t/(γh)). Use the same Taylor bound as for return. Denote the tightened forward and reverse bounds with b+c₁ added by L,Vr. Each is used only on its own receiving-side exit.

## Crossing with a pole

Use the remote auxiliary x* defined by h_1(x*)=Y_1, y=Y_1−h_1(f), and g=70(x*−(V−ℓ_0)). On y>0, w≥g/ρ and g≤G_c=G(M+0.01+kr,l(m)). This follows by the same gap argument, with G_c≥h l(m). Entry above that bound at y=0 would make y decrease. For pole boxes T∈[T_min,T_max] with positive lower bounds on T and ρ, use the optional stronger inequality

    g + q e² min(y,1) ≤ G_c.

At or above this boundary the gap derivative is at most 2q e²/l−e/γ by the actual delivery. The clipped y derivative is at most q e²/l. Use e'≤(M+0.05)/T_min and 0≤e≤M+0.05=J. Thus the test 2qJ+2q l J/T_min+q²J³<l/γ suffices by integration on an excursion. Zero q requires no extra test.

Set

    a=max(G_c+b, γ(E+c₁)+0.00001)
    K=h_0(f)+h_1(f+a/70),    A=R_0+h_1(f)+max(0,y),    d₀=max(0,K−A).

Here A≥S. If head drop is v>0 below f, d₀≥70v+a when y≤0. For y>0 use x*≤x_0+(G_c+b−q e² min(y,1))/70, so d₀≥140v+q e² min(y,1). At y<1 also d₀≥70v+a−1. Consequently d₀=0 forces full command. At S≥K the remote drop must also exceed f, since otherwise R_0≤h_0(f+(E+c₁)/70) by the ordinary reverse gap. At launch d₀>9. For α=B/5.6 the command deficit is at most 140αv globally by clipping and the small branch. This gives the following two upper bounds for the command deficit and for −d₀' on d₀>0. Write F=i(k)+0.01−M+e.

| Region | Command deficit | Rate |
|---|---|---|
| y>0 | min(αd₀, α max(0,d₀−q e²,2(d₀−a+1))) | F+l(m) |
| y≤0 | 2α max(0,d₀−a) | F+max(0,W_1−min(a−d₀,(a−d₀)/γ))/l |

The second wire estimate uses 70(x_1−f)≤W_1 and 70(x_0−f)≥min(a−d₀,(a−d₀)/γ). The derivative of an absolutely continuous function is zero almost everywhere on a level set. Thus possible ties do not need a switching count.

In filters.py the comparison graph e≤P(d₀) starts at J for d₀≥9. On each segment of length Δ headed toward zero let U,P be its right and left heights. A constant cap piece needs no test. Otherwise use the right d₀ and e≥max(0,U−Δ) in the command bounds C_i, and e≤U in the upper rates R_i. Check both inequalities

    0≤U−P≤Δ,       (U−P) T_max max(0,R_i) < Δ(P−C_i).

At equality this makes the derivative of e−P(d₀) negative on either slope. Finitely many strict inequalities and continuity of the upper estimates give the same on a narrow strip above the graph, excluding an excursion by integration. At d₀=0 the command deficit vanishes. For the box including ρ=0 use P=J. On an excursion of S above K take the last equality. From it the deficit decays exponentially from at most P(0). Hence the excess is at most T_max times the integral from μ to max(μ,P(0)) of 1−μ/x. For μ=0 the value is T_max P(0). For μ>0 reduce the log argument to [1,2) by powers of two, and lower-bound each log z by twice the sum of odd powers of (z−1)/(z+1) divided by their degrees through 17. All omitted terms are positive.

At either exit the secants instead require, with H=70(d−f),

    S−K ≥ min(2H−L−a, 2H−Vr−a, H+γ(H−Vr−a))−W_0−W_1.

Here L,Vr,a<H are checked. Compare the upper excess strictly against this reserve. This calculation uses the tightened gap only for the tap reaching the boundary.

For fixed delays through 1 ps or a mixture of mean age at most 1 ps, a zero command deficit after the last S=K costs at most J times the mean age by integrating over ages. In the tight resistance boxes improve that estimate. Until d₀ first exceeds q=min(9,J/α) going backwards, its backward rate is bounded by the larger of the two rate bounds with d₀=q and e=J. Call this R. The old command deficit at age t is at most min(J,Lt) for

    L = R max(α, J/(a+J/(2α)), J/q).

Indeed use the two command bounds above without quadratic credit, and cap the second by J. Any earlier time including prehistory is covered since launch has d₀>9. For a delay integrate this ramp up to the maximum normalized delay. For survival bounded by exp(−t), integrate against that survival to obtain L(1−exp(−J/L)), using exp(−x)≥max(0,1−x/128)^128. For the mean-0.5 class use J/2. These bounds transfer to convex mixtures by linearity.

## Upper and high

Add σ times the expected small-command integral from t−age to t to the head charge and translate down by 0.05 times mean age. Its width is at most 0.10 times mean age and delivery of this branch is replaced by the present command. A pole is an exponential kernel with constant small-command prehistory carrying the entire initial current. This is an identity for integrated charges. Boost is nonnegative.

When ℓ_0≥V+0.01, any last actual visit of the head to V−0.11 is separated by a rise of at least 8.4 in H_0(ℓ_0). The remote gain is at least min(z,γz) where z=8.4−D−E−b−c₁, by the two inverse gaps and widths. The total gain in time t is at most (0.06+4r)t+B E[age]. Thus the elapsed time is at least the quotient used by rise_high. The remaining boost is bounded by B times the survival there, using a strict delay cutoff, exponential tail or Markov for the mean-0.5 class. If there was no visit, boost is zero. This verifies a uniform allowance 0.034. Apply the static pair proof with the shifted widths, head rate kr+0.01+0.034−0.05 and remote rate mr. The smaller reference is 0.0101, and the head comparison uses H_0(ℓ_0) before the shift, so the rate applies on a neighborhood. This excludes a rise to 0.065.

For H use the drop sign, both references 0.010 and raw H widths with small-current shift. Write b,bp for the full and plateau head widths and a for the remote full width. Both draws are bounded above by j=N I_idle. At the head the present keeper gives 0.05 and boost can be discarded. Keep head, remote and total comparison charges below X,Y,Y, where

    Y=γ(b+ρ_max(j+δ)+0.00001),   X=γ(Y+a)/(γ+1)+0.00001.

From plateau start decrease Y at rate δ until the same formula with bp. At a sum contact the head charge is nonnegative and 2j−0.04<−δ. At a remote contact the head is nonpositive, giving outward transfer >j+δ. At a head contact the other charge is at most Y−X and X/γ>Y−X+a, so the wire helps while j−0.04<−γδ/(γ+1). Strict rate slack and continuity of the small branch suffice at equality. The code tests (X+bp)/70+0.010 at the earliest observation. At every later time it can only decrease.

## Low with a last crossing

Here m counts **head lows**, k all selected at the head. If m=0 there must be a remote low. On the plateau let b be the exact head width for this split and r₁ the padded remote plateau width. Measure charge from V−0.11 and denote by Q the lower head inverse charge, by Y the upper remote inverse charge and by Z=Q+Y the total. Write J for delivered boost in this section only. Let H,F bound head and total rates apart from boost and internal wire, paying 0.06 for small drive and noise, the direct plateau lower bound on each guaranteed low, and r on other selected terminals. Then Z'≤F+J. Define G(x)=max(x,x/γ), u=2/γ. On the plateau

    ρQ' ≤ G(Z−Q) − min(Q,Q/γ) + ρ(H+J)
         ≤ G(Z) + ρ(H+J) + max(−uQ,−2Q).

Indeed remote displacement times 70 is at most G(Z−Q) and the head displacement at least min(Q,Q/γ). The two slopes of G give the inequality for either sign of Q. Use the first inequality in the grid and the second for simple positive excursions. Normally take the last crossing of the **actual** head voltage. If at observation it is still ≤V−0.11 the test is immediate. Otherwise after such a crossing the boost command is zero and Q starts ≤0. For four head lows with a delay or kernel mixture use the last Q=0 instead. If Q≤0 at observation the result already follows. At all times a charge bound Q+b<2.8 gives the desired read level.

Use ℓ_1^p for the lower remote inverse using the plateau endpoint. On the plateau define z=70(ℓ_1^p−U_0). Let n be the sum of head raw draw ceiling, 0.06 and remote reverse allowance. Then

    z' ≤ n−J/γ−min(2z/ρ,2z/(γρ)).

For a pole use E=min(T,ρ)J²/(2B). For a mixture or delay use the integral of actual past delivered boost since plateau start with weight exp(−2 age/ρ). Both obey E'≤J−2E/ρ. Thus when z+E/γ≥0 its rate is ≤n−2(z+E/γ)/(γρ). The entry upper bound 10 uses the original reverse gap plus the full remote width and ρB/2. At and after physical time wake the computed decay bounds the excess by 0.00015/γ. For a box ρ≤h set

    K=γ(γhn/2+b)+r₁+0.00015.

If the actual head is v≥0 below the reference, Q≤−70v and U_0 is at most b/70 above the actual voltage. Hence

    Z ≤ K−140v−E/γ.

For negative remote displacement use the lower secant slope on the negative terms of the bound. For a Q crossing, enlarge K by γ times the scaled head history allowance since U_0−ℓ_0^p can cost two histories. The same inequality holds with the lower inverse v below reference. In either version a crossing at s has d=K−Z(s)≥E(s)/γ. The boost command everywhere after wake is ≤min(B,α[K−Z−E/γ]_+).

**Four head lows.** First run the unrestricted last-crossing grid, requiring Q+b<3.1 for this pattern. The earlier-crossing test is repeated at physical time S−19 for the entire suffix from there. The remote tap has only idle, nonnegative draws. With a head displacement at most 3.1/70 above reference the remote Y therefore satisfies

    Y' ≤ (3.1−(Y−r₁)/γ)/ρ       when Y≥3.1γ+r₁.

Its initial bound is 13 from the rise test. At s≥S−12 this gives Y(s)≤3.1γ+r₁+13 exp(−7λ_min/(γh)) for the box with upper end h. Use this second ceiling on Z(s) in the grid. A crossing earlier than S−12 is handled by the earlier-crossing test using all four signal supports. This order of proof avoids using the observation bound as an assumption.

For this pattern in a delay component additionally bound Q' by N=B+H+(K+0.001)/l for positive box lower edge l. The inverse gap plus the two one-sided widths bounds the wire term by (K+0.001)/l. The last Q=0 and the fact that the actual voltage lies above its lower inverse show that the old boost command at age a≤1 was at most 2αNa. The entire history needed here follows wake. Intersect this bound with the ramp below. A mixture uses the same crossing for all three future-input estimates.

**Earlier crossings.** If there is no plateau crossing, Z at plateau start is bounded by the larger of two alternatives. Without an earlier visit pay 2γ·70·0.1145 and both full widths at launch. With a visit use the ordinary reverse gap and both full widths at the last such visit, plus B times mean age. Both alternatives allow (0.06+4r) times the entire normalized pre-plateau length. For a plateau crossing through wake, use the original reverse gap, head width and remote full width. From wake through late use K. For the suffix with no new command subtract the larger guaranteed discharge given by F or by the integrated signal on max(1,m) lows with their separate bursts. All remaining boost area costs at most B times mean age. On the last three normalized units use the resulting uniform total Z bound and bound J by the tail after the minimum elapsed time. Start Q below γ·70·0.175 by the rise guard. The scalar rate inequality bounds final Q by that start times exp(−3u/ρ_max) plus the nonnegative forcing bound divided by u, by comparison on positive excursions. The checks include normalization, all placements and burst costs.

**Pole after late.** On d=max(0,K−Z) use the same piecewise graph principle as for the lower guard. At each right end use the upper command bound with E=min(l,T_min) [U−Δ]_+²/(2B), and gain max(0,U+F). Require on each non-cap piece that the left graph height exceeds this command bound by a fixed margin. A violation above the graph decreases J itself at least at margin/T, since the command estimate decreases with J. It cannot last from wake to late by the displayed elapsed-time check. Cap pieces need no strict decay. Once below, the slope test excludes all further violations. At the last crossing the future input is thus bounded by the right graph height times exp(−t/T_max).

**Delay and kernels.** For a past age a from the crossing the old boost command is at most L(a)=min(B,α[d+(B+F)a]) from the total rate. For ages before wake this bound has already reached the cap. A delay of at most D leaves at elapsed time t the bound L(D−t) up to D and zero thereafter. For exponential survival use the improved bound on the integral of past J,

    min(Ba, B(a−v)+γd exp(2v/l)),    0≤v≤a,   l>0.

Indeed E(s)≤γd controls the recent segment of length v. The code advances a running upper bound by the smaller of adding B times the age step or using the new exponential allowance. Upper-bound exp(0.02/l) by 1/(1−0.02/l) when available and drop this option when larger than the total cap on the integration range. Add F times the lower age, take the increasing hull and cap at B. Use B beyond age 10. Integrating this staircase against an exponential age by upper survival bounds on its jumps bounds the remaining output, with an additional factor exp(−t). A pole and this alternative both use exp(−h/T)≤1/(1+h/T) to advance the envelope.

**Finite response.** Compare with a scalar x from zero using the two-sided Q inequality at equality, replacing Z by K−d+Ft+∫J. This right side is increasing in Z and convex jointly in x and the input. A convex combination of solutions is therefore a supersolution for the combined future input, with the same actual past and d. This is why the mixture theorem uses individual future-input envelopes without assuming each component could itself produce the past.

The code response.cpp encloses each time step of length h from a nonnegative upper bound X. Use the larger endpoint of the linear total bound and a constant current upper bound. If the resulting right-hand numerator at X is L>0, add δ with

    L ≤ max(u,ρ/h+u/2)δ.

The first option is a constant barrier. For the second, draw a chord from X to X+δ over any positive part of the step. A solution higher at the end would have a last contact. On the final portion its average is at least X+δ/2, while its average slope cannot exceed δ/h. This is a contradiction. The same estimate holds for negative X in the auxiliary zero-input calculation because the negative feedback slope has magnitude at least u on both sides. Once the forcing and total are decreasing and the barrier suffices, no more steps are needed. Check the stopping condition explicitly. Initial d ranges through 8, thereafter all command caps apply and Z only decreases with larger d. All rounding directions are in the code, using 10⁷ units per mA, fC or scaled ps. Each resistance box includes arbitrarily small positive ρ when its lower edge is zero.

## The reported radius for the long pole

For fixed margins this proof uses two nested enclosures. Freeze the inverse-gap, approach and observation calculations at the upper knot w₁. The post-crossing excess alone uses the linear reserve μ(w)=M−0.01−l(4)−l(0). It is valid to keep the larger pre-crossing rates: all smaller widenings are contained. At a fixed crossing deficit ceiling P the excess for given normalized T is the integral over t≥0 of max(0,P exp(−t/T)−μ(w)). As a function of w this is convex. Evaluate the rational log upper bounds at w₀,w₁. Their affine chord dominates the true cost on the whole slab. In every resistance, placement and pole box require this chord below the corresponding necessary charge for an exit. The least of these exact affine roots and the source and input limits is the reported supremum for this test. Below w₀ use containment at w₀. The two knots are proof parameters selected near the limiting comparison. The stated fraction for T2p is the exact threshold of these specified inequalities. It does not optimize knot choice, graph, current supports, or circuit trajectories.
