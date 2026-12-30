import Write

/-! Integer tests for the finite driver. The endpoints in the marked
block are compared to port.ledger during replay. Voltages are mV,
currents nA, slopes micro-fF, terminal charges micro-fC. Multiply
a slope by a voltage or a terminal charge by 1000 to get nano-fC. -/
namespace Write.Drive

structure Port where
  qmin : Int
  qmax : Int
  imin : Int
  imax : Int
  cmin : Int
  cmax : Int
  cross : Int
  slack : Int

-- PORT DATA
def idleH : Port := ⟨-33912, 979817, -79, 1, 799891, 1115378, 2, 799891⟩
def idleL : Port := ⟨-33912, 979817, -3, 4321, 799879, 1115368, 486, 799747⟩
def free : Port := ⟨-34061, 980355, -156, 278814, 782945, 1115567, 282701, 517070⟩
def high : Port := ⟨420463, 944067, -1, 1847222, 762929, 1003992, 556433, 216808⟩
def low : Port := ⟨-651185, 96464, -1533155, 1067556, 170059, 2423634, 1114982, 50077⟩
def spanH : Int := 280
def spanL : Int := 240
def cellSlack : Int := 1775715
def drainSlack : Int := 50077
-- END DATA

def current : Int := 3300000
def cLo := 90000000 + 63 * min idleH.cmin idleL.cmin
def cHi := 110000000 + 63 * max idleH.cmax idleL.cmax
def error := 63 * max (idleH.cross * spanH) (idleL.cross * spanL)
def magnitude (p : Port) := max (-p.imin) p.imax
def reverseDraw (p : Port) := max 0 (-p.imin)
def load (p : Port) (f : Port → Int) :=
  63 * max (f idleH) (f idleL) + f p + 10000
def cost (p : Port) := 100000000 + error + 1000 * (p.qmax - p.qmin)

def Good (p : Port) (gap : Int) : Prop :=
  load p magnitude < current ∧ cost p < cLo * gap

theorem slopes : 0 < cellSlack ∧ 0 < 90000000 + 64*drainSlack ∧ 0 < cLo ∧
    33 * 100000 = current := by decide +kernel

-- Nine mV is the available excursion even from the looser later launch.
-- Eight mV is the tighter final motion during recharge.
theorem margins : Good free 8 ∧ Good high 9 ∧ Good low 9 := by
  unfold Good
  decide +kernel

/-- A first hit would require a charge jump of at least cLo times the
gap, on a suffix where the controller is saturated against the excursion. -/
theorem exclude {R : Type} [LE R] [Add R] (a : Axis R) {dt q : R}
    {p : Port} {gap : Int} (good : Good p gap) (nonneg : a.z 0 ≤ dt)
    (hit : a.z (cLo*gap) ≤ q)
    (balance : q ≤ a.z (cost p) + a.mul (1000 * (load p magnitude - current)) dt) :
    False := by
  obtain ⟨income,headroom⟩ := good
  have e := a.add (a.refl (a.z (cost p))) (a.nonpos
    (show 1000 * (load p magnitude - current) ≤ 0 by omega) nonneg)
  rw [a.zero] at e
  exact (Int.not_le.mpr headroom) (a.reflect (a.trans hit (a.trans balance e)))

def Clears (f : Port → Int) (time distance : Int) :=
  cHi * distance + cost free < 1000 * time * (current - load free f)

theorem first : Clears reverseDraw 51 (1003-50-33) := by unfold Clears; decide +kernel
theorem later : Clears reverseDraw 53 (1041-50-33) := by unfold Clears; decide +kernel
theorem recharge : Clears magnitude 65 (1000-33) := by unfold Clears; decide +kernel

theorem noMiss {R : Type} [LE R] [Add R] (a : Axis R)
    {f : Port → Int} {time distance : Int}
    (enough : Clears f time distance)
    (miss : a.z (1000*time*(current - load free f)) ≤ a.z (cHi*distance + cost free)) :
    False := (Int.not_le.mpr enough) (a.reflect miss)

#print axioms slopes
#print axioms margins
#print axioms first
#print axioms later
#print axioms recharge
#print axioms exclude
#print axioms noMiss
end Write.Drive
