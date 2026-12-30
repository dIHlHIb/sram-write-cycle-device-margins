import Half

/-! Exact scalar conditions after accounting for the entire possible
driver state excursion on each segment. Use nA, mV and nano-fC. -/
namespace Write.Drive
open Write.Instance

def limit : Int := 2300000
def lagCost (p : Port) := cost p + 2 * 1080 * limit

def guarded (p : Port) : Prop :=
  load p magnitude < limit ∧ lagCost p < cLo * 45

theorem allGuards : limit = 460000 * 5 ∧ 2 * 1080 * limit = 4968000000 ∧
    guarded free ∧ guarded high ∧ guarded low ∧ guarded bothPort := by
  unfold guarded
  decide +kernel

def enoughTime (f : Port → Int) (t d : Int) : Prop :=
  cHi * d + lagCost free < 1000 * t * (limit - load free f)

theorem timing : enoughTime reverseDraw 78 (1003 - 55) ∧
    enoughTime reverseDraw 82 (1050 - 55) ∧
    enoughTime magnitude 114 (1000 - 5) ∧
    enoughTime magnitude (114 - 65) (50 - 5) := by
  unfold enoughTime
  decide +kernel

#print axioms allGuards
#print axioms timing
end Write.Drive
