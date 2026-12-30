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

## Rebuilding the write intervals from the card

```sh
python3 check.py --card /path/to/45nm_HP.pm --companion /path/to/sram-hold-charge-certificate
```

This compiles the interval programs, encloses charge and current over the whole voltage chart, regenerates all five
write ledgers and compares them byte for byte with the supplied ones. Then `write/reject.py` and `write/search.py`
can be run on the folder `card` that it leaves under `build/`. **Do not pass that folder on:** it contains the card's values in another form.
The compiler must use IEEE binary64 with round-to-nearest, without excess precision, contraction or reassociation.
Tested only on arm64 macOS with Apple clang.

The margins use intervals the companion package already publishes. Their own rebuild from the card is described there.

## Credit

W. Zhao and Y. Cao, "New generation of predictive technology model for sub-45nm early design exploration",
*IEEE Trans. Electron Devices* 53(11), 2006.
