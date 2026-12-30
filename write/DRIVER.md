# A finite driver on a lumped pair

**One 91 ps write.** With the driver below, 51 ps to establish the line bands, a rise by 10 ps and 30 ps on the plateau suffice for both nodes to take their intended signs. The time includes preparation and excludes the subsequent falling edge. Use the [main certificate](PROOF.md), [port ledger](evidence/port.ledger) and `driver.py`. Use 64 rows, an equipotential pair, a fixed 90–110 fF external shunt per line in addition to all drain charges, and 0.10 fC absolute line injection per sliding 10 ps per line. Both lines start within 3 mV of 1 V. No coupling, delay, extra switching charge or sense load. All storage assumptions in the main proof apply. The other columns stay within their specified guard. The final section proves this for arbitrary address changes with the same drivers.

Let w be the certified upper endpoint of the low band. On the intended low line set v=w/2 and on the other v=1. At actual voltage b supply

    p(b) = clip(g(v−b), −J, J),     g = 100 mS, J = 3.300 mA.

Allow 51 ps of preparation with every row off. Then follow the word-line timing in the main proof. Keep both drivers through the fall. Optionally switch the low target to 1 at deselection, with all word lines subsequently off. Only the commanded current changes. This symmetric source and sink is a new write controller. The read controller does not implement it.

## Reduction

Use the idle-only invariant `idle.levels` for the other 63 rows. It is checked by precisely the storage tests of §4 of the main proof on the full off range. For the chosen row use the symmetric G during setup and the main argument afterwards. Before applying any exclusions, `ports.cpp` also checks the storage diagonal slack after subtracting the access source-to-drain cross magnitude and a lower bound d for the diagonal drain derivative minus its source cross magnitude. Require the former positive and 90+64d positive. The full coupled charge map is then strictly diagonally dominant. The same existence and continuation argument applies to this enlarged system on each of the setup, active and off domains, switching on their common interior in state.

For an idle drain bound its slope in line voltage in [l,u], absolute source slope by a and absolute current by i. Cover the entire storage-source interval for each stored orientation, with span s. Use

    C− = 90 + 63 min l,    C+ = 110 + 63 max u,
    ε = 63 max(a s),       I = 63 max i.

The extrema are over the two orientations. On a segment use the selected drain's charge span q and current magnitude j in one of the following domains. Use the full G-kept storage hull from all modes and both sides when the word line is off. With active drive use the respective source tiles and gate bins of all G-kept edge records. These cover even the plateau. `free` means WL=0 with arbitrary line in [0,1.10]. `high` and `low` refer to the corresponding drive bands at any allowed gate. For these individual drain enclosures only the source, gate and that drain enter.

Integrate each line equation. Split the change of an idle drain charge into its secant in b at fixed source and its residual in source at fixed b. This puts all idle line secants on the left with the shunt. On any segment of duration t in a listed domain, in either orientation σ=±1,

    Ceff σ Δb ≤ ∫ σ p + (I+j+0.010)t + q+ε+0.10,    C− ≤ Ceff ≤ C+.

Here the selected drain charge enters as a negative increment before taking absolute values. The affine line budget follows by partition into sliding windows. Applying the same estimate with σ reversed also gives the opposite inequality. Keep Ceff fixed only within this integrated identity. No voltage derivative estimate is needed.

## Crossing tests

Put δ=J/g. For each domain set R=J−I−j−0.010 and B=q+ε+0.10. Require R>0. On a suffix where the driver is saturated opposite an outward excursion, the maximum excursion is at most B/C−. Check

    B < C− (width − max(δ,0.003)),

with width 0.05 for `high` and `free`, and v for `low`. On the high side take the last crossing at distance δ from 1, since the initial 3 mV allowance is smaller than δ. For a later launch already past that threshold in the adverse direction, use the initial instant if the line stays past the threshold. A first hit of either high boundary is impossible. While preparing the low line, the same test in `free` bars a rise to 1.05 from the initial upper allowance or the last 1+δ. A drop to zero would have traversed the suffix from v−δ to zero in `low`, also impossible.

If the low line has not reached v+δ by the end of preparation, its entire drive has been −J. To oppose discharge a terminal must supply current. For this test only put j⁻ = max(0,−inf I_selected) and i⁻ = max(0,−inf I_idle), using physical currents **into** the access drains. Then R⁻ = J−63i⁻−j⁻−0.010. The integrated lower bound for the fall in `free` requires

    51 R⁻ ≤ C+ (1.003−v−δ) + B.

The program checks strict violation. After the first crossing of v+δ, a rise to w must include the entire suffix from v+δ to w inside `low`. A drop to zero remains impossible. These suffix tests continue across row edges because the charge identities include the gate displacement. When the target changes back to 1, the lower test remains valid below v−δ and the upper test at 1.05 uses the last 1+δ with WL off. The selected drain still satisfies the `low` enclosure at a low voltage and the `high` enclosure at a high voltage.

Take the earliest possible exit anywhere, including any storage contact. All comparisons hold on closed prefixes through that exit. This proves the drive bands for evaluation and the off range afterwards. The argument applies to an equipotential pair. Resistance between the driver and the cells and the physical feasibility of its feedback speed remain open.


## Numbers in the calculation

The target commands are 0.050 and 1 V, with saturation at ±33 mV of error. Each selected line has a separate 3.300 mA cap in each direction. This is an instantaneous idealized law, including the ability to sink current. The two final sections give finite protection for the other columns.

The idle-only certificate retains 407 records with 2,925 contact comparisons. Its storage hulls are [0.860,1.140] and [−0.120,0.120]. The coupled storage slack is at least 1.775715 fF, with line slack at least 93.204928 fF. In the integrated bound C− = 140.392377 fF, C+ = 180.268814 fF, ε = 0.00734832 fC and I = 0.272223 mA.

| Selected port | Drain charge in fC | Physical draw in mA | Current slack ≥ in mA | Excursion charge slack ≥ in fC |
|---|---|---|---:|---:|
| free | [−0.034061,0.980355] | [−0.000156,0.278814] | 2.738963 | 1.264906 |
| high | [0.420463,0.944067] | [−0.000001,1.847222] | 1.170555 | 1.755718 |
| low | [−0.651185,0.096464] | [−1.533155,1.067556] | 1.484622 | 1.531673 |

The maximum opposing current per idle drain during setup is 0.000079 mA. Thus R⁻ ≥ 3.284867 mA and 51 R⁻ exceeds the required charge by at least 0.559143 fC. Budget windows are continuous across all switches.

## Repeating on the same column

**After 65 ps of recharge, allow 53 ps for the next setup.** With a 10 ps rise, later writes complete within 93 ps from the new driver command. At deselection command both targets to 1, with the same gain and cap, and hold every row off for at least 65 ps. After that the word choice and data can change. Continue the original history of every disturbance.

* **Storage.** For the written row start at M, keeping the new orientation. [The return calculation](restore.cpp) runs the moving-level test on the off records for 55 one-ps slices and checks every contact afresh, with 176,737 comparisons in the [ledger](evidence/restore.ledger). The last vector lies componentwise below the idle-only vector, which in turn lies below M. Other rows stayed in the idle-only set all along. Thus all 64 rows are interchangeable again. The line accounting may still treat the written row separately through the end of recharge.
* **Recharging.** In the two signs use the full `free` port. Starting in [0,1.05], voltage error has magnitude at most 1. Each line visits the interval [1−δ,1+δ] by 65 ps, since otherwise support of the same sign throughout gives 65 R ≤ C+ (1−δ)+B. The strict reverse holds by more than 2.590887 fC. After any visit the voltage error stays below 0.041 since C− (0.041−δ)−B ≥ 0.001374 fC. This last margin is small.
* **Next launch.** Replace the initial 0.003 allowance in all guard comparisons by 0.041. The remaining width 0.009 still pays B/C− in every domain. Replace 1.003 by 1.041 in the setup comparison. Then 53 R⁻ exceeds C+ (1.041−v−δ)+B by at least 0.278662 fC. These estimates cover the full new setup with the selected row already designated for bookkeeping. They include every pattern of the 63 other bits.

The original setup bound is from the specified first release. The 65 ps begins when the word line has returned to zero. Thus the 91 and 93 ps write deadlines exclude the trailing edge and the following recharge. The final section adds the handoff for changing the written column.

[Drive.lean](Drive.lean) checks the two diagonal tests, the saturated rate comparisons, the 8 and 9 mV charge tests and all three clearance inequalities directly in nA and billionths of a fC. The 8 mV test for the off port also covers the 9 and 17 mV cases. These are scalar comparisons. The reduction of a coupled circuit to the stated crossing or missed-deadline inequalities remains the argument above.

## Finite protection of the other columns

The same 100 mS, 3.300 mA law can hold both targets at 1 V continuously on any other 64-row column. Give each line its own driver and the same shunt and injection allowances. This argument uses the original K0 and K16 storage comparison in Section 2 of the companion capacity proof. Designate the one row touched by this operation for the entire interval from setup to the next setup. The other 63 stay in K16. The designated row is in K0 even through the 16-step return to K16, since the recovery levels are nested. Use its old labels.

The [exact comparisons](other.py) use only the companion file `capacity/evidence/ports.csv`, copied here as [ports.csv](../margins/data/ports.csv). Its entries are multiples of 10⁻⁹. Take `idle_H` and `idle_L` for the 63, including a source span at most 0.106 V from `ready_H` and `ready_L`. Use `IH`, `IL`, `QH` and `QL` over every word-line value for the designated row. They apply on the entire read guard. With the line reduction above,

    C− > 140,   C+ < 165,   ε < 0.0003,   I < 0.0254,
    j ≤ 1.335177687,   q ≤ 0.979945290 − 0.201506088,
    R > 1.929,   B < 0.879.

Start within 3 mV or, on a later operation, within 41 mV of 1 V. An exit at error 50 mV would require at least 9 mV of outward movement against a saturated driver. Even 8 mV costs over 1.120 fC, greater than B. On any 2 ps interval without a visit to error at most 33 mV, the line would move inwards by at most 17 mV. This would require 2 R ≤ 0.017 C+ + B, contradicted by 3.858 > 3.684. After a visit the same 8 mV test keeps error below 41 mV. Thus on the next setup the row designation may change. This proof of the half-select guard uses no sensing-time assumption. It concerns columns kept under this command on every operation.

## Choosing a new column on any operation

**Any row, column and data bit may change at every command.** Use a separate driver on every line in a finite array of the 64-row columns, with the stated shunts and budgets. Use ideal shared word lines, one addressed cell per operation and no other coupling. On every other column keep both targets at 1 V. The argument in this section replaces the preceding fixed-column comparison so that all cells use the same charge coordinates and can change roles.

Designate the cell on the addressed row in each such column. The other 63 cells stay in the idle set. For the designated cell keep the original bit orientation. The [extra check](half.cpp) covers the whole storage chart with both access drains in [0.95,1.05]. For each storage tile use one off record and the same 25 active gate bins as in the write proof. The coupled diagonal checks before exclusions give storage slack at least 1.804894 fF and drain slack at least 0.216808 fF before adding line shunts.

Use the static levels in row three of the [both-high ledger](evidence/half.ledger). They include the idle set. The contact test of Section 4 in the [paper proof](PROOF.md) keeps 46,924 of 918,944 records with 134,871 possible contacts, giving H in [0.610,1.260], L in [−0.180,0.400]. This applies through setup, the active pulse, fall and subsequent idle. It is a different guarantee from the read sets, with a wider voltage range and an explicit handoff to the written-column storage sets.

Over the entire source hull [−0.180,1.260] and all effective word-line gates, the designated drain charge is in [0.412833,0.939617] fC and physical current in [−0.000001,1.967452] mA. With the same 63 idle ports, R ≥ 1.050325 mA and B ≤ 0.63413232 fC. Even the 8 mV excursion test leaves 0.489006696 fC. From the 3 or 41 mV launch allowance, a first exit at 50 mV requires at least 9 mV against saturation, which is impossible. The line visits error at most 33 mV within 15 ps of starting recharge, since a miss would require 15 R ≤ 0.017 C+ + B, false by over 12 fC. The 8 mV test then gives the next launch allowance. Apply all tests on closed prefixes up to the earliest exit in any cell or line.

At deselection the both-high levels need not lie below M. Apply six one-ps moving comparisons on the full off records. The ledger alternates each contact summary and the next levels. The six checked steps preserve the old signs and end inside M. The 55 previously checked steps from M then give the idle set. All cells thus meet the same idle bounds and all lines the same 41 mV allowance by 65 ps, regardless of the previous address. Choosing a new row and column starts the same proof with the actual charges, offsets and disturbance histories. No appeal to independent trials is needed.

[Half.lean](Half.lean) checks entry, retention, the six transitions into M, composition with the 55-step return and the port comparisons. The voltage extrema during the six and 55 individual recovery steps are checked by C++ and Python. See [the first-order variant](LAG.md) for a separate controller.
