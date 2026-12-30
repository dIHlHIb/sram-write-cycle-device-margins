# Writing one cell with its neighbours still live

**A 30 ps plateau suffices with the intended low drain anywhere in [0,0.100] V.** Use the opposite drain in [0.95,1.05] V. At a fixed 0.320 V instead, a permissible offset corner defeats an arbitrarily long pulse. These are sufficient and adverse examples. The boundary between them is open.

| Quantity | Certified value |
|---|---|
| Time in the word-line plateau [0.98,1] | 30 ps |
| Intended H and L at 30 ps and during the continued plateau | H ≥ 0.680, L ≤ 0.180 |
| Intended H and L through the fall and thereafter while preserved | H ≥ 0.550, L ≤ 0.290 |
| Half-selected row in other guarded columns | Each original rail error < 0.35 |
| All other rows of the written column | H ≥ 0.550, L ≤ 0.290 in their original orientation |
| Time required even to have H ≥ 0.5 and L ≤ 0.5 from the opposite initial rails | ≥ 2.520 ps |
| Fixed 0.320 V adverse input | Old high ≥ 0.650, old low ≤ 0.270 for every pulse length |

The clock starts at the beginning of the guaranteed plateau for the 30 ps upper bound. The 2.520 ps lower bound starts at the initial rail box with off word lines and includes the approach to the plateau. The clocks need not agree. The [driver calculation](DRIVER.md) and its [first-order variant](LAG.md) establish the actual voltages on equipotential pairs. They also give a stronger scheduling result with a common idle set for all columns. The numerical half-select bounds for that scheduling result are H ≥ 0.610 and L ≤ 0.400 in their stored orientation. The rail error < 0.35 in the table uses the original fixed-column comparison only.

Time is in ps, potential in V, capacitance in fF, charge in fC and current in mA. All stated thresholds are rationals. This is a comparison-model argument. It has no human review.

## 1. Interface and conclusion for a fixed written column

Use the 1 V, 27 °C cell in `capacity/PROOF.md` §§1–2 of the companion hold and read package, including its exact four-terminal law and the scalar conventions of `read/PROOF.md` §1. The source files specifying the functions are `capacity/src/device.h` and `law.hpp` with the pinned predictive input. Both pull-ups, both pull-downs and the two n access devices have width 1 μm, drawn length 45 nm, drain/source areas 1.0/1.1 × 10⁻¹³ m² and perimeters 1.3/1.2 μm. Each storage node has 0.2 fF extra to ground. Rails, bodies and row controls are ideal. The access sources are storage nodes. Each inverter pair has drains at one storage node, gates at the other. All six series gate offsets per cell are separate fixed numbers in [−0.030,0.030], acting on both charges and currents. Use quasi-static continuous charges and the devicewise closed convex hull of joint current limits with storage observation error up to 10⁻¹² V, including storage-driven gates. No observation error is added to line or word voltages.

Take any finite array, e.g. 64 rows per column. Storage starts within 0.25 mV of designated rails. On each storage node allow a separate locally integrable signed injection, with integral of magnitude at most 0.05 in **every sliding 10 ps**. Extend by zero before the beginning. Allow arbitrary correlation and unbounded peaks, excluding impulses.

The interface is the **actual voltage at each access drain**. Prescribe continuous line voltages. This admits ideal voltage drivers. Equivalently, the conclusions about storage apply along any solution of extra circuitry meeting the same voltage contract. A line injection, including the 0.10 fC per sliding 10 ps allowed in the read model, is absorbed by an ideal voltage driver or must be included when establishing the actual voltages. There is no additional direct path into storage. No bound on the strength, response time, switching energy or spatial uniformity of a physical write driver is assumed to follow from the read clamp.

* Keep all word lines off during setup. In the written column allow either line in [0,1.10] while off. Before enabling the row, bring the intended high side to [0.95,1.05] and the intended low side to [0,0.100]. Hold these bands continuously until that word line is back at zero. All other word lines stay zero.
* The chosen word line can move continuously anywhere in [0,1], including during its edges. Give it a continuous interval of at least 30 ps inside [0.98,1], with no upper bound on the duration. Time the guarantee from the start of that interval. Allow arbitrary additional time inside the write bands before and after the interval, including on the falling edge. With the read protocol's rise by 10 ps, add at most 10 ps to the deadline measured from the start of the rise.
* On every other column keep both lines in [0.70,1.10], including on the active row. A simple choice is two ideal 1 V sources. At the start of the first setup use the published initial line condition within 3 mV of 1 V for these columns. If issuing successive operations on the same written column, provide at least 16 ps all-off between pulses for the other columns. There is no reset of storage, offset or noise. The written column alone needs no such delay. Use schedules with no finite accumulation of switches.

The selected cell holds the intended polarity from the deadline, through deselection and subsequent idle time. Thus opposite data **flip** and equal data stay correct. Every other cell keeps its current polarity until deliberately rewritten. A high is strictly above 0.5 and a low strictly below 0.5. The guarantee concerns both storage voltages together and includes their behaviour after the write drive is removed. The written column may be written again in either direction with arbitrary row choice. This voltage-only proof fixes the written column. For changing columns, the [additional handoff proof](DRIVER.md#choosing-a-new-column-on-any-operation) uses [0.95,1.05] V on both lines of every other column. It requires the finite implementation’s recovery period.

## 2. Why more device information is necessary

The hold certificate fixes WL at zero. The multirow storage certificate keeps the original bit throughout arbitrary selection in the read line guard. In particular even an infinitely long read cannot supply the requested write guarantee. Those tables do not contain active source charge or signed current for a low drain below 0.70, voltage tiles through the switching region, off-row comparisons along the enlarged line excursion or full-chart inverse slopes there. Their read-side port bounds concern **drain** current. They cannot substitute for storage flow. We evaluate the missing quantities using the same device equations and mismatch box.

For the unmodified columns use the local storage argument of `capacity/PROOF.md` §2. Its selected K0 levels use only the cell's own word line in [0,1] and both drains in [0.70,1.10]. Its 344,393 retained records give storage deviations below 0.35 V. Initial membership, the idle K16 invariant, the enlargement to K0 and the 16 one-ps contractions back to K16 use the same persistent histories as below. No sensing-time or line-current premise enters those local tests. This proves half-select safety, including the fall, even for the prescribed-voltage interface. Alternatively, any accompanying read circuit proving these line conditions and initial membership suffices.

## 3. New enclosures

Label the two nodes H and L according to the **desired** bit. In a cell being preserved use its stored labels. Use the physical charges Q=(Q_H,Q_L), including the two shunts. Do not change a charge reference when the bit changes. With F the negative sum of terminal currents into devices and u the injected currents,

    Q′ = F + u  almost everywhere.

The storage charges absorb all feedthrough from moving gates and lines. No derivative bound or monotonicity is needed on a control.

`device.cpp` uses the original outward interval implementation with the same card reader, rounding guards, analytic remainders and derivative jets. It calls both closed exchange branches whenever applicable. Each device box has integer mV endpoints enclosed by interval division. Storage-driven arguments get 2 × 10⁻¹² V padding. Gate ranges include the physical offsets before p-device sign normalization. A failed branch guard triggers a covering bisection or rejection. There is no dropping of boxes. The program returns intervals for the charge and conductive current of each required terminal. It also bounds below the diagonal derivative of that terminal's charge minus the absolute cross-storage derivative. The access cross term is zero for this test because the drain voltage is an input. Lower endpoints are rounded down and upper endpoints up after interval multiplication by 10⁶.

`check.cpp` checks contiguous coverage of each requested voltage, gate and drain range. It assembles physical charge and inward flow intervals from both inverter drains, both gates on the opposite side, the access source and the shunt. A p-device reverses both voltage and charge signs, preserving the diagonal derivative. A gate offset remains constant. Losing correlation by hulling enclosing boxes is safe. Each storage tile pairs with the entire off range or with a covering interval of the common row command. The plateau has its own narrower cover. All boxes are closed. Adjacent pieces cover endpoints even in the presence of the current convention in §1. Over each full tile row the checker requires the sum of derivative slacks, with the shunt added, to be strictly positive **before** removing any records.

For fixed controls and offsets, take a component of largest absolute voltage difference between two storage states. Integrating on the straight segment in the chart, the corresponding charge difference has this sign and magnitude at least the common positive slack times the distance in the maximum norm. Piecewise smooth charges agree on exchange boundaries. This gives an injective map with Lipschitz inverse on its image. On chart interiors the image is open by invariance of domain. The boundary of a small voltage ball is separated from its centre in charge by at least the radius times the slack. Continuity in controls therefore gives a common local inverse neighbourhood. The inclusion in charge variables has compact convex values with closed graph in state, measurable time dependence and local integrable bounds. Local absolutely continuous solutions exist by the usual differential inclusion existence theorem. A bounded-time trajectory staying away from the chart boundary has a limiting charge by the integrable derivative bound, then a limiting voltage by the inverse. The boundary exclusions below give continuation. This argument is for prescribed voltages. It proves no existence theorem for unspecified external drivers.

## 4. Moving charge inequalities

For injection on node i put

    A_i(t) = max_{0≤s≤t} ∫[s,t] (|u_i| − 0.005).

Complete 10 ps windows contribute at most zero, and the remaining interval at most 0.05. Subtracting the running minimum from the primitive gives an absolutely continuous history with 0 ≤ A_i ≤ 0.05 and A_i′ ≥ |u_i| − 0.005 almost everywhere. The variation of the running minimum on an interval is bounded by the primitive's variation there.

For each integer pair in `dir` divide by its 1-norm to get p. Repeated directions are harmless. Carry the strict inequalities

    X_p = p·Q − Σ_i |p_i| A_i < K_p.

All levels and projected quantities in the finite check use millionths of the stated charge and current units. Thus X′_p ≤ p·F + 5000 in those units. Use constant levels, or interpolate linearly from k to h ≤ k over one ps. For every tile and control record the following tests suffice.

1. Keep the record if the lower endpoint of p·Q is at most k_p + 50000 for **every** p. No kept record may touch the chart boundary. Required logic bounds must hold over each kept voltage tile.
2. If the upper endpoint of p·Q reaches h_p on a kept record, require

       upper(p·F) + 5000 + k_p − h_p ≤ −50.

Round lower and upper projections outward to integers, including **after** division by the direction norm. The code compares before division by multiplying through by the positive norm n. In particular floor(z/n) > K is equivalent to z ≥ (K+1)n, and ceil(z/n) < K to z ≤ (K−1)n. The flow comparison has an integer right hand side, so the same ceiling can be taken there. For an input with no disturbance both history allowances can be replaced by zero. All arithmetic after the outward rounding uses signed integers. Input ranges and fixed small coefficients keep sums and products within 64 bits.

Indeed, up to a first equality the current record is kept because the histories are capped. The voltage cannot hit the chart boundary first. At equality for p, all records accumulating from the left are closed and meet both tests for p. There are finitely many. Almost everywhere just before equality the derivative of X_p − K_p is at most −50 in the scaled units. Integration contradicts the earlier strict inequality. This works at ties and at the right endpoint. At a switch finish the left argument first. Histories and charges are continuous.

## 5. How to read a witness

Each row of the levels file lists one integer per direction. The first is the symmetric outer set G, the second the stored set M. The rest are the sequence k₀ = G, …, k_N ending inside M. The static checks for G and M cover all allowed idle and write-edge conditions. M is contained in G. The starting rectangles are checked against M in stored orientation, directly on the off tiles meeting the rails. Exchanging sides and their histories preserves G. Hence a new selection starts in G even for opposite data.

Each of the N one-ps steps uses §4 on the plateau. There is also a static test for k_N on the plateau. At N the state is in M and the voltage tiles give the specified polarity. M preserves it through further drive, return of the word line and idle, including line restoration. Cells with the desired data can use M from the outset. Other rows in this column use M with their own stored orientation and the full idle drain range. This proves the simultaneous result by induction.

The search is optional. For a kept record, let z and f be upward integer projections of p·Q and p·F. In a one-ps step, taking h_p at least the smaller of z+1 and k_p+f+5050 suffices for that record. Taking the maximum over records proposes a level. The replay makes all contact tests afresh. No assumption of optimality enters.

## 6. Two tests against overclaiming

**Early arrival.** Use H,L for the desired orientation of an initially opposite bit. Put D = (Q_H−Q_L)/2 − (A_H+A_L)/2 in the same scaled units. An upper bound at initial release follows by exchanging the starting boxes. A lower bound at simultaneous H ≥ 0.5, L ≤ 0.5 follows by scanning every kept G record meeting both voltage conditions and charging 50000 for history. Divide the gap into consecutive bands [x,y]. While D is in one such band, (Q_H−Q_L)/2 is in [x,y+50000]. Over all intersecting records let c be the maximum of 1 and the upward bound on (F_H−F_L)/2 plus 5000. Traversing the band takes at least (y−x)/c ps by integration. Take the last x before the first y. These intervals are disjoint except at endpoints even with ringing. Sum the rational lower bounds. This calculation starts at the specified rail launch. It need not apply to a later pulse starting closer to the switching boundary.

**Weak drive.** To disprove a relaxed low-line bound, name H and L by the old data. Set both inverter offsets at H to −30 mV and both at L to +30 mV. Set both access offsets to −30 mV. Start at the exact old rails. Use zero disturbance. With all word lines off, ramp the line attached to H from 1 to 0.320 V, keeping the L line at 1. Keep these line voltages fixed, raise the word line linearly from zero to 0.98 in 10 ps, hold for an arbitrarily long interval and return it to zero in 4 ps. Restore the low line with the word line off. The same first-contact test for a **single static set** covers off operation and every effective gate from −0.030 to 0.950 with these two fixed lines. Strict containment of the starting box, inward flow and the old voltage signs give a genuine nonwrite, including release. The current selection need not be unique. This is a counterexample for any proposed protocol admitting that input, with no assertion of a sharp threshold.


## 7. Finite evidence and limits

The chart on each storage terminal is [−0.440,1.440] with 188 closed 10 mV intervals. Each of the 35,344 storage tiles is paired with one idle record and 25 active 40 mV row-command bins. Each active bin [a,b] uses independent effective access gates in [a−30,b+30] mV, hence includes every physical offset pair. The plateau uses the full range [950,1030] mV. The weak test pairs each tile with one idle record and 49 active 20 mV bins shifted down 30 mV. Inverter gate bounds also include the fixed offset box, specialized to the adverse signs for the weak test. In the input grids, device gate increments may be finer than the assembled bins. The two driven ports get 5 mV increments in gate and drain on the plateau. The source and drain exchange checks include equality.

| Replay | Records retained | Contacts checked | Minimum storage slack over full chart |
|---|---:|---:|---:|
| G | 320,474 of 918,944 | 324,039 | 1.879167 fF |
| M | 49,190 of 918,944 | 125,988 | same |
| k₃₀ static plateau | 1,102 of 35,344 | 3,653 | same |
| Adverse invariant | 29,066 of 1,767,200 | 27,576 | 2.116505 fF |

The [write ledger](evidence/write.ledger) gives 719,646 contact comparisons across G, M, all 30 slices and the static endpoint. Its smallest inward margin after paying for the history and motion is 50 nA. The [adverse ledger](evidence/trap.ledger) gives 63 nA. Those margins measure the witness tests, not the physical distance to failure. The lower-time bands are summed exactly by `audit.py` before rounding down to femtoseconds. The C++ diagnostic separately rounds down each band before adding, giving a weaker bound. See the [replay notes](README.md) for the dependency boundary.

There is no claim for negative line undershoot, a word line above 1 V, uncontrolled pulses on other rows, supply movement, other cell dimensions or a physical fabrication process. No read threshold or old-data stability result implies the upper write deadline. Conversely a failed numerical search for a different level or shorter duration is not a nonwrite proof. Only §6 supplies the stated adverse guarantees.
