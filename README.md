# Write cycle and device margins of a clamped SRAM column

Several rows of an SRAM column can be read at once if a clamp keeps the bit lines inside a voltage
guard in which every stored bit is proved safe. The companion package [**sram-hold-charge-certificate**](https://github.com/dIHlHIb/sram-hold-charge-certificate) proves such a read guard for one model
cell. This package treats the two questions it leaves open:

1. **Can the same cell also be written, with a proved deadline, while every other cell keeps its bit?** Yes, in 30 ps of full word-line drive under the setup and line contract below.
2. **How far may the currents that the cells draw from the lines move before the read proofs stop working?** By less than 5.677 % for four rows or less than 0.012 % for eight. This takes the storage guarantee as given. If the currents inside the cells move as well, also require the separate storage test below.

The claims are theorems about **one mathematical transistor model at one supply (1 V) and one temperature (27 °C)**.
There is **no silicon, no layout and no extracted wiring** behind them.

**AI-produced. The mathematics, programs and text were written by AI systems. No human has reviewed them.**

## Check it

```sh
python3 check.py
```

The last line is `PASS`. It takes seconds and needs Python 3.10+ and a C++17 compiler (GCC or Clang as `c++`, or set `CXX`).
No installation, network, circuit simulator or model card. Files are written to `build/` only.

```sh
LEAN=/path/to/lean python3 check.py --lean      # also the Lean proofs: Lean 4.19.0, no Mathlib, about 0.6 GB
python3 check.py --card CARD --companion DIR    # also rebuild the write intervals from the model card
```

The optional build needs the archived card and companion commit `180a95b36b5a872a264295ac7b07a98ec20e82cc`. The bundled margin inputs come from a different edition. See [companion versions](MODEL.md#companion-versions) for the two checkouts and their digests.

The last form takes about half a minute and is explained in [MODEL.md](MODEL.md). **The PTM model card and the BSIM source are not included.**

## 1. The write cycle

Cell: six transistors, each 1 µm × 45 nm with its own fixed gate offset anywhere within ±30 mV, 0.2 fF extra per storage node.
Disturbance: locally integrable current without impulses, at most 0.05 fC absolute per storage node in every sliding 10 ps, with arbitrary pulse shapes and no time limit.

**Contract at the cell.** Start each cell within 0.25 mV of its designated opposite rails. Use continuous actual drain voltages and continuous word lines in [0,1] V. Keep all words off during setup and unselected words off throughout. Both lines of the written column must stay in [0,1.10] V while off. Before the row opens, bring one line to 0–100 mV and the other to 950–1050 mV. Keep the
selected word line at 0.98–1 V for at least 30 ps without a break. Hold both bands until it is back at zero.

Carry storage, offsets and disturbance histories through every operation. Exclude infinitely many switches in finite time.

**Fixed written column.** Start both lines of every other column within 3 mV of 1 V. Keep them in [0.70,1.10] V and allow at least 16 ps with all words off between pulses. Each storage node in those columns stays strictly within 0.35 V of its original rail. At 1 V this gives H > 650 mV and L < 350 mV.

**Changing columns.** The [handoff proof](write/DRIVER.md#choosing-a-new-column-on-any-operation) keeps both lines of each other column at 950–1050 mV and uses the full driver recovery below. All cells return to a common idle set, so the next address can change. The last row of the table gives the wider voltage bounds for the half-selected cell in this schedule.

| Cell | High node at least | Low node at most |
|---|---:|---:|
| Written cell, after 30 ps and for the rest of the plateau | 680 mV | 180 mV |
| Written cell through the fall and afterwards, and other rows of that column, while preserved in the fixed-column comparison | 550 mV | 290 mV |
| Same row in the other columns under the handoff conditions above, both lines held at 950–1050 mV | 610 mV | 400 mV |

An opposite bit flips and an equal bit stays. No other cell changes its bit. Preservation lasts until the cell is deliberately rewritten. When a column changes roles, use the voltage bounds for its new role.

**With a finite driver.** Start both lines within 3 mV of 1 V. Use 64 rows, 90–110 fF per line plus the drains, at most 0.10 fC absolute disturbance per line in every sliding 10 ps, targets
50 mV and 1 V, one driver per line that can source and sink. Times run from the command to the end of the 30 ps and include a 10 ps rise.
They exclude the fall and the recharge. Keep the write targets through the fall. At deselection set both targets to 1 V with all words off for at least the recharge time in the table. Any row, column and bit may then follow.

| Driver per line | First write | Later writes | Recharge between |
|---|---:|---:|---:|
| Instantaneous, 100 mS, ±3.300 mA | 91 ps | 93 ps | 65 ps |
| First-order lag up to 1.08 ps, 460 mS, ±2.300 mA | 118 ps | 122 ps | 114 ps |

**A counterexample on the other side.** With the low line at 320 mV instead, one allowed choice of offsets keeps the
old bit however long the pulse lasts, with no disturbance at all. Between 100 and 320 mV nothing is claimed. 30 ps is sufficient, not shown to be necessary.

One margin is thin: after recharge the instantaneous driver's last test has 0.001374 fC to spare.

## 2. How far may the currents move?

The read proofs use intervals for the current each cell draws from a line. Widen **every one of these line-current intervals
at once**, including the joint current and storage flow bounds, outwards by w times the absolute value of each endpoint. Charges and the storage guarantee stay as they are. The table gives sufficient cutoffs rounded down. Use w strictly below the displayed percentage. "Two taps" means a resistor of up to 20 Ω splits each line.

| Guarantee of the read guard | Sufficient cutoff for w | 5 %? | 10 %? |
|---|---:|:---:|:---:|
| 1–4 rows at 3.300 mA | 5.677 % | yes | no |
| 1–8 rows at 6.213 mA | 0.01235 % | no | no |
| Two taps, 1–4 rows, instantaneous clamp | 5.135 % | yes | no |
| Two taps, 1–4 rows, fixed delay ≤ 1 ps, or first-order pole ≤ 1.08 ps | 5.567 % | yes | no |
| Two taps, 1–4 rows, first-order pole ≤ 2 ps | 3.022 % | no | no |
| *Changed design:* 1–4 rows at 3.45 mA, 50/24 ps | 10.515 % | yes | yes |
| *Changed design:* 1–8 rows at 6.85 mA, 55/25 ps | 10.328 % | yes | yes |
| *Changed design:* two taps, 32+32 cells, 55 fF per half, 3.45 mA, 80/40 ps, delay ≤ 1 ps or pole ≤ 2 ps | 10.515 % | yes | yes |

Pairs such as 50/24 ps are the earliest sensing time and the shortest precharge. All 17 limits, with exact fractions, are in
[margins/results/margins.csv](margins/results/margins.csv).

**Three warnings.**

* **If the storage currents move as well**, by the same fraction, require **w < 0.0265 %** as well for the original storage phase summary (positive reads only). No clamp rating repairs this. The larger numbers above need the storage guarantee from somewhere else.
* **"One row more is impossible" is far more fragile than "this many rows work".** With five equal bits, *one particular* choice of offsets and disturbances with 90 fF on both lines and full drive until 434 ps takes a line out of the guard under every policy with the same 3.300 mA cap. That statement survives a widening of 0.0100 %. The nine-row version survives 0.0000069 %. Leaving the guard does not mean that a bit is lost.
* A limit is where **this proof** stops, not where a circuit fails.

The two pole guarantees are not in the companion package. [margins/FILTERS.md](margins/FILTERS.md) argues them on paper, with one program for the arithmetic.
**This is the least checked part of the package:** no Lean proof and no second program is supplied. The pole must start each read within ±0.05 mA and be cut off at once for precharge.

## How each part is established

| Part | Lean 4 | Program with outward-rounded intervals | Paper proof |
|---|---|---|---|
| Write, level and driver tests on the ledgers | yes | yes (integers) | |
| Write, voltage readings during recovery, the starting box, the 2.520 ps lower bound, the check with the read bounds | no | yes (integers or fractions) | |
| Write, from those tests to "every trajectory" | conditional theorem | | circuit equations, existence, offsets, driver and lag |
| Write, the ledgers themselves (transistor charge and current) | no | yes, rebuilt only with `--card` | |
| Margins | no | no: exact fractions, plus one integer program for the delay and pole cases | everything else |
| Current intervals used by the margins | no | taken from the companion package | |

**What Lean does not show:** that the transistor equations give the intervals in the ledgers, or that a circuit satisfies the hypotheses of the
theorems. See [PROOF.md](PROOF.md) for the exact statements.

## What is not claimed

* Any other supply, temperature, transistor size or cell. No interpolation, no supply droop.
* Silicon, a foundry process, yield, a layout, coupling between lines, or agreement with a circuit simulator.
* A write through a resistive (two-tap) line, a write driver with 2 ps lag, lines below 0 V, a word line above 1 V.
* A tolerance for independent errors of the single transistors. The widening applies to the assembled line currents.
* That any number here is optimal.

## Files

| | |
|---|---|
| [PROOF.md](PROOF.md) | the statements and a map of the proofs |
| [MODEL.md](MODEL.md) | where to get the card, digests, rebuild from the card |
| [write/](write/README.md) | write cycle: [proof](write/PROOF.md), [driver](write/DRIVER.md), [lag](write/LAG.md), programs, Lean, ledgers |
| [margins/](margins/PROOF.md) | margins: [line proof](margins/PROOF.md), [delay and pole](margins/FILTERS.md), programs, inputs, results |
| [check.py](check.py) | the one command |
| [SHA256SUMS](SHA256SUMS) | digest of every other file |

## Related work

Found in a scoped search, which **does not establish priority**. The descriptions rest on abstracts and search summaries.

* Y. Song, H. Yu, S. M. Pudukotai Dinakarrao and G. Shi, [SRAM Dynamic Stability Verification by Reachability Analysis with Consideration of Threshold Voltage Variation](https://mason.gmu.edu/%7Espudukot/Files/Conferences/ISPD13.pdf) (ISPD 2013), and the journal version by Song, Yu and Pudukotai Dinakarrao, [Reachability-Based Robustness Verification and Optimization of SRAM Dynamic Stability Under Process Variations](https://mason.gmu.edu/~spudukot/Files/TCAD14.pdf) (TCAD 2014). They verify write, read and hold with sets of states, treat threshold variation in all transistors together and are the closest work we found.
* The shortest word-line pulse that flips a cell is a standard measure of writability. See Gupta and Calhoun, [Dynamic Write VMIN and Yield Estimation for Nanoscale SRAMs](https://rlpvlsi.ece.virginia.edu/sites/rlpvlsi.virginia.edu/files/Dynamic%20Write%20VMIN%20and%20Yield%20Estimation%20for%20Nanoscale%20SRAMs.pdf). Such studies are statistical and simulation-based.

We found no published bound that covers all offsets in a box, all disturbance shapes within a sliding budget, the other rows and columns, and repeated writes.

## Licence and citation

Code and data: [MIT](LICENSE). Text: [CC BY 4.0](LICENSE-TEXT.md). Author: dIHlHIb. See [CITATION.cff](CITATION.cff).
