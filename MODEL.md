# The model and what is not in this package

**Not here: the PTM model card, any table of its values, and the BSIM4 source code.** Neither is
needed for `python3 check.py`. The card is needed only to rebuild the device intervals.

## The transistor card

The parameters are those of the **PTM 45 nm high-performance bulk card** ("PTM High Performance 45nm
Metal Gate / High-K / Strained-Si, nominal Vdd = 1.0V"). Get it from the
[Predictive Technology Model site](https://mec.umn.edu/ptm), entry "45nm PTM: HP" under bulk CMOS.
That site states no permission to redistribute its files. The file used here has `version = 4.0` in its header lines and

    SHA-256 67416a8a667c8e78398de4fc5500bb76cac63bb632de0cc0d3d5d49747d0a183

The replay refuses any other file. The digest is also in [write/pins.json](write/pins.json).

## The transistor equations

BSIM4 is the work of the [UC Berkeley BSIM group](https://bsim.berkeley.edu/models/bsim4/). The source
code and the manual are available there. **No BSIM source file is read, compiled or needed by any program
here**, so there is no such file to pin. The equations actually used were written for this work after the BSIM4 4.8
formulation. They are the files `capacity/src/device.h` and `capacity/src/law.hpp` of the companion package
[**sram-hold-charge-certificate**](https://github.com/dIHlHIb/sram-hold-charge-certificate) (same author). Their digests and those of the ten other files used from that folder are in
[write/pins.json](write/pins.json). Every claim is about those equations, not about a simulator or another BSIM4 implementation.

## Companion versions

The ordinary check and `--lean` use the bundled ledgers and margin data. They need no companion checkout.

* **Read margins.** The [public hold revision](https://github.com/dIHlHIb/sram-hold-charge-certificate/tree/d030f5aa277a5667130d6452ace1d21b3d824654) (`d030f5aa277a5667130d6452ace1d21b3d824654`) supplies the same `capacity/evidence/ports.csv` and `levels.csv` but prints rounded coverage. The accompanying hold edition (local commit `661cc55880b0a8dfe31c6e60ff1c2f2b0db8aa92`, based on that public revision) supplies all three files byte for byte, including `coverage.txt` with exact binary64 endpoints. Its coverage SHA-256 is `407f9c43cb0334fd14fd25b4f3c1c82e46ad5103583222d3b85397addae24f7a`. The three hashes in [tolerances.py](margins/tolerances.py) identify these inputs independently of how that edition is published.
* **Optional write rebuild.** Use [commit 180a95b](https://github.com/dIHlHIb/sram-hold-charge-certificate/tree/180a95b36b5a872a264295ac7b07a98ec20e82cc) (`180a95b36b5a872a264295ac7b07a98ec20e82cc`). Its `capacity/` directory meets all twelve source digests in [write/pins.json](write/pins.json). At `d030f5a` the file `src/replay.py` differs. The accompanying edition also changes `src/column.hpp`, `src/exact.py` and `src/ports.cpp`. Use the old checkout only for these build inputs. The [dated correction](https://github.com/dIHlHIb/sram-hold-charge-certificate/blob/d030f5aa277a5667130d6452ace1d21b3d824654/README.md#correction-of-31-december-2026) to the hold proof still applies. The archived card digest above is a separate requirement, even for a card with the same parameter values.

## Rebuilding the write intervals from the card

```sh
git clone --no-checkout https://github.com/dIHlHIb/sram-hold-charge-certificate.git ../hold-for-write
git -C ../hold-for-write checkout --detach 180a95b36b5a872a264295ac7b07a98ec20e82cc
python3 check.py --card /path/to/45nm_HP.pm --companion ../hold-for-write
```

This compiles the interval programs, encloses charge and current over the whole voltage chart, regenerates all five
write ledgers and compares them byte for byte with the supplied ones. Then `write/reject.py` and `write/search.py`
can be run on the folder `card` that it leaves under `build/`. **Do not pass that folder on:** it contains the card's values in another form.
The compiler must use IEEE binary64 with round-to-nearest, without excess precision, contraction or reassociation.
Tested only on arm64 macOS with Apple clang.

For the margins, use the accompanying hold edition and its capacity replay to regenerate the full-precision coverage. See [the data provenance](margins/PROOF.md#where-the-inputs-come-from).

## Credit

W. Zhao and Y. Cao, "New generation of predictive technology model for sub-45nm early design exploration",
*IEEE Trans. Electron Devices* 53(11), 2006.
