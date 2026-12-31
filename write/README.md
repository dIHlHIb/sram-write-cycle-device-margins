# The write cycle

The statement and its limits are in the [package README](../README.md). The proofs are [PROOF.md](PROOF.md) (voltage contract at the cell), [DRIVER.md](DRIVER.md) (finite driver, any next address) and [LAG.md](LAG.md) (first-order lag). AI-produced, no human review.

`python3 ../check.py` runs everything below that needs no card. The parts can also be run alone, each with a new folder outside `write/`:

```sh
python3 -B replay.py NEW --part ledger                  # integer ledgers, driver and lag inequalities
python3 -B replay.py NEW --part lean                    # the same and the ten Lean modules (LEAN or PATH)
python3 -B replay.py NEW --part device --card CARD --capacity COMPANION/capacity
python3 -B reject.py NEW                                # after the device part: broken inputs are refused
python3 -B search.py NEW                                # after the device part: the short-pulse search
python3 -B other.py ../margins/data/ports.csv           # half-selected columns with the published read bounds
```

For the device command, `COMPANION` is the hold checkout at `180a95b36b5a872a264295ac7b07a98ec20e82cc`. Use the [archived card and checkout instructions](../MODEL.md#companion-versions).

The first two trust the stored coverage and flow summaries. The third regenerates them from the card and compares them byte for byte. The [search log](evidence/search.txt) shows a success at 29 ps with only 20 mV of high-side margin after release. At 28 ps the search does not separate the two bits. That is a failed search, not a lost bit.

A separate lower bound of 2.520 ps applies to the first moment at which both nodes have crossed half supply, starting from the opposite rails with the word line off. Its clock differs from that of the 30 ps.

## Checking the proof boundary

* `device.cpp` uses the companion interval implementation and supplies outward-rounded boxes. `check.cpp` checks gate, drain and storage coverage, constructs storage rows in physical signs and tests every retained record using integers. It separately checks a weak write and the time needed even to attain both switching thresholds. `ports.cpp` gives additional bounds for a finite source, `restore.cpp` checks the idle handoff and `half.cpp` checks the both-high cell and its six-step transfer into the common recovery sequence.
* `audit.py` verifies the ledger independently of C++ arithmetic and constructs the Lean instance in the build directory. `driver.py` checks the line estimates with exact fractions. The archived evidence contains inequalities and aggregate counts, with no parameter table.
* `Write.lean` handles the first equality over the finite face set, the charge cap, the test for a possible contact and its exclusion by the integrated flow inequality. `Sequence.lean` joins segments on an unchanged state. `Receipt.lean` connects Boolean checks to the path theorem. The generated [Result.lean](evidence/Result.lean) uses kernel reduction on the levels and per-face current ceilings. [CoolA](evidence/CoolA.lean) and [CoolB](evidence/CoolB.lean) split the 55 return steps into two compilations. [Cycle.lean](Cycle.lean) proves return and induction from these ledgers, with a separate idle-row result. [Drive.lean](Drive.lean) checks the finite-source charge margins and time inequalities with the port inputs linked to the ledger. Its last two comparison theorems require the integrated circuit bounds. No native decision procedure is used. The replay regenerates and compares all three data modules.
* [Half.lean](Half.lean) proves the conditional half-select comparison and its return to the idle set. `halfcheck.py` checks the levels and margins in `half.ledger` and generates the data block checked against that module. The last four entries of `bothPort` are unused placeholders. Its slope checks use the separate chart-wide minima. [Lag.lean](Lag.lean) and `lag.py` check the scalar lag inequalities, including the inequality ensuring a late visit to the central band when changing address.
* Lean assumes an ordered additive axis with integer scaling, first attainment of each individual continuous crossing, charge and memory bounds, coverage, the local integrated comparison, the record-to-ledger relation and the implications for voltage tiles. The segment count has the interpretation of elapsed ps for the unit-time slices on paper. The real instance, current law, C++ enclosures, disturbance-history construction, inverse, existence, time-band lower bound, published read-set reduction, actual late visits, physical sign convention and reduction of the driver to the integrated comparisons are outside Lean.

[Kernel check log](evidence/kernel.txt)

The cycle theorem gives the endpoint state for reuse and the signs in the release and final idle segments. The general storage theorem can also be applied with M during recovery. The concrete 55-step induction checks the endpoint transfer, with the intermediate voltage readout in the off calculation checked by C++ and Python. All of these Lean results are conditional on segment hypotheses.

As a diagnostic only, `sample.cpp` reassembles 320 point boxes through the original signed-deviation evaluator, with zero inverter shifts and varying access shifts. It tests both nodes against the new absolute-charge enclosures. It shares transistor code and cannot detect a common error in the law.

The transistor law and numerical methods build on the MIT-licensed SRAM hold and read work. The predictive parameters originate with PTM (W. Zhao and Y. Cao, IEEE TED 53(11), 2006), and the compact model formulation with the UC Berkeley BSIM group. The source distribution contains no BSIM source code.

## Reading the evidence

The directions are the normalized pairs in `check.cpp`. Each levels-file row gives the 24 integers in that order. In the write ledger the header gives the full-chart diagonal slack in millionths of a fF, the chart endpoints and mesh width in mV, the low voltage ceiling in mV and the number of ps. Each layer row gives its name, kept count, paired minimum and maximum of H then L in mV, then 24 pairs of possible contact count and ceiling on projected inward flow in nA. Empty contacts use −100000000 as a sentinel. The last rows give the band crossings for the lower-time bound. The other ledgers use the same order for storage layers. The port rows after the idle check give drain-charge and drain-current intervals, line-slope interval, cross magnitude and diagonal slack in millionths of the corresponding units.
