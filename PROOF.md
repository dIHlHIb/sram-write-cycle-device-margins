# Statements and proof map

AI-produced, no human review. Units: V, mA, fC, fF, ps. "Companion" is the package sram-hold-charge-certificate.

## Common model

Six transistors with the quasi-static charge and current equations of the companion's `capacity/src/law.hpp`, evaluated for the
PTM 45 nm HP card at 27 °C with a 1 V supply. Rails and bodies are ideal. Each gate has a fixed series offset in [−0.030,0.030], six
independent values per cell. Locally integrable storage current u satisfies ∫|u| ≤ 0.05 on **every** interval of 10 ps. Where source and drain exchange
roles the current may take any value in the closed convex hull of its limits. The conclusions hold for every solution of the resulting differential inclusion.

## Theorem 1: write

*Hypotheses.* Fix the written column. Start each cell within 0.25 mV of its designated opposite rails. Actual access-drain voltages are continuous. Both lines of the fixed written column stay in [0,1.10] while off. All word lines are zero during setup. The line on the intended low side is in [0,0.100], the other in
[0.95,1.05], from before the selected word line leaves zero until it is back at zero. The word line moves continuously in [0,1] and stays in [0.98,1]
for at least 30 ps without interruption. All other word lines are zero. On other columns both lines start within 3 mV of 1 V and stay in [0.70,1.10]. Allow at least 16 ps all-off between pulses for these columns. Carry storage and disturbance histories across operations. No switches accumulate in finite time. Changing columns requires the separate [handoff](write/DRIVER.md) with both other lines in [0.95,1.05] and driver recovery.

*Conclusion.* From 30 ps into that continuous plateau to the end of the plateau the written cell has its intended high ≥ 0.680 and low ≤ 0.180. Until deliberately rewritten, it then has high ≥ 0.550 and low ≤ 0.290,
as has every other row of the column in its own orientation. Every cell of the other columns keeps its bit, with each node strictly less than 0.35 V from its rail while the written column stays fixed.

*Proof.* [write/PROOF.md](write/PROOF.md) §§1–5. Twenty-four signed combinations of the two storage charges, corrected by a disturbance history between 0 and 0.05, stay below levels that
fall once per ps. The program encloses charge and current on every 10 mV voltage tile. At each possible first contact it tests that the flow points inwards by at least 50 nA after all costs.

## Theorem 2: drivers

For 64 rows on one equipotential pair initially within 3 mV of 1 V, with the driver and line disturbance hypotheses of [DRIVER.md](write/DRIVER.md) and [LAG.md](write/LAG.md) and 90–110 fF per line, both drivers in the README produce the required write bands, in the stated times. After the stated recharge any row, column and
bit may follow, without resetting offsets, charges, disturbance histories or driver state. In each other column both drivers target 1 V and keep the drains in [0.95,1.05]. Recovery places every cell in a common idle set. This argument gives high ≥ 0.610 and low ≤ 0.400 for the half-selected cell in its stored orientation. This argument does not establish the fixed-column rail-error bound of Theorem 1.

*Proof.* [write/DRIVER.md](write/DRIVER.md) and, for the lag, [write/LAG.md](write/LAG.md).

## Theorem 3: a write that fails

At 0.320 instead of at most 0.100 there is an allowed offset choice for which the old bit survives a word-line plateau at 0.98 of any length, with old high ≥ 0.650 and old low ≤ 0.270 and no disturbance.

*Proof.* [write/PROOF.md](write/PROOF.md) §6.

## Theorem 4: margins

Let a read guarantee of [margins/results/margins.csv](margins/results/margins.csv) have exact limit W from `limit_fraction`. The percentage column rounds down. The circuit, clamp law and schedule of each row are listed in [margins/PROOF.md](margins/PROOF.md). Replace each line-current interval [l,h] of the companion,
including the joint supports of current and storage flow, by [l−w|l|, h+w|h|] with 0 ≤ w < W. Keep charges, storage bounds and controls. Then

* for rows L*, M*, T* and D*: both lines stay in (0.70,1.10), a line whose selected cells are all high reads above 0.97, a line with any selected low reads below 0.93, and each line is back within 3 mV (one tap) or 4.5 mV (two taps) of 1 V after precharge,
* for rows X*: *the one adverse input described there* takes a line out of the guard by the stated time, under every policy with the stated cap that has a continuing solution and no extra charge reservoir. Other inputs with the same number of rows may be safe.

In the X4far row, no head policy helps, whatever its current. Rows M* need selected cells that do not all store the same bit.

*Proof.* [margins/PROOF.md](margins/PROOF.md). Each guarantee is a finite list of inequalities A − wB > 0, and W is the smallest A/B. Delay and pole: [margins/FILTERS.md](margins/FILTERS.md).

These margins presuppose the storage guarantee for the changed cell. If the signed storage flows widen by w too, also require w < 3038726882754297856/11437080046450937500981 for the positive-read storage phase summary (w in fraction units).

## What Lean proves

Lean 4.19.0, without Mathlib, for the write part only. The axioms reported are `propext`, `Classical.choice` and `Quot.sound`. There is no `sorry` and no native evaluation.

| File | Content |
|---|---|
| [Write](write/Write.lean), [Sequence](write/Sequence.lean), [Receipt](write/Receipt.lean) | first contact, disturbance cost, moving levels, joining segments, from a Boolean test to the theorem |
| [Result](write/evidence/Result.lean) | the 30 write steps, retention, exchange of the two sides, and the failing write of Theorem 3 |
| [CoolA](write/evidence/CoolA.lean), [CoolB](write/evidence/CoolB.lean), [Cycle](write/Cycle.lean) | the 55 return steps and any number of cycles |
| [Drive](write/Drive.lean), [Lag](write/Lag.lean), [Half](write/Half.lean) | the driver inequalities, the lag inequalities, the selected row in other columns |

**These theorems are conditional.** They assume an ordered time and charge axis, a first contact for every crossing, the disturbance-history bounds,
that every moment of the trajectory lies in some ledger record, and that the record's flow bound holds there. A path that meets these hypotheses need not be a circuit. The link from the transistor equations is made by the interval program and on paper.
Lean's `write` theorem concerns signs and levels. The voltage bounds in millivolts are in the ledger, and Lean takes the correspondence between records and voltages as a hypothesis. The driver theorems check inequalities. The reduction of a coupled circuit to them is on paper.

## What to trust

1. The model equations as a definition, and the paper arguments listed above.
2. For the write ledgers: the interval program, the compiler and IEEE binary64 arithmetic. `--card` repeats this run. It does not test the program against another one.
3. For the margins: the companion's published intervals and exact fraction arithmetic in Python.
4. For `--lean`: the Lean kernel.
