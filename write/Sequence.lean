import Write

namespace Write
variable {R : Type} [LE R] [Add R] {a : Axis R}

def Weaker (k h : Level) : Prop := ∀ i, k i ≤ h i

/-- The edge after a step may enlarge a level. -/
inductive Plan : Level → List Layer → Level → Prop
  | finish {k h} : Weaker k h → Plan k [] h
  | step {k h c cs} : Weaker k c.k → c.Pass 5000 →
      Plan c.h cs h → Plan k (c :: cs) h

/-- Segments are joined on the entire state, history included. -/
inductive Path (a : Axis R) : State R → List Layer → State R → Prop
  | done (x) : Path a x [] x
  | append {c cs y} (s : Segment a c 50000 5000) : s.Audit →
      Path a (s.x s.stop) cs y → Path a (s.x s.start) (c :: cs) y

theorem along {x y : State R} {steps : List Layer} {k h : Level}
    (p : Path a x steps y) (l : Plan k steps h) (init : Inside a k x) :
    Inside a h y := by
  induction p generalizing k with
  | done x =>
    cases l with
    | finish kh => exact enlarge init kh
  | append s audit _ ih =>
    cases l with
    | step le pass rest => exact ih rest (s.transfer pass audit (enlarge init le))

/-- A written state survives every time in an arbitrary following segment
covered by the stored invariant, including a continuous falling edge. -/
theorem write {g : Level} {cs : List Layer} {m : Layer} {x : State R}
    (plan : Plan g cs m.k) (ready : Inside a g x)
    (tail : Segment a m 50000 5000) (drive : Path a x cs (tail.x tail.start))
    (pass : m.Pass 5000) (ledger : tail.Audit)
    (signs : ∀ t, tail.dom t → ∀ r, tail.occurs t r → r.kept 50000 m.k → Bit r) :
    Inside a m.h (tail.x tail.stop) ∧
      ∀ t, tail.dom t → ∃ r, tail.occurs t r ∧ Bit r := by
  have entry := along drive plan ready
  exact ⟨tail.transfer pass ledger entry, tail.storage pass ledger entry signs⟩

/-- Renaming the two sides exchanges direction pairs and their histories. -/
theorem relabel {m g : Level} {x y : State R} (p : Face → Face)
    (levels : ∀ i, m (p i) ≤ g i)
    (charge : ∀ i, y.q i = x.q (p i)) (hist : ∀ i, y.mem i = x.mem (p i))
    (prior : Inside a m x) : Inside a g y := by
  intro i
  rw [charge, hist]
  exact fun e => prior (p i) (a.trans (a.add (a.mono (levels i)) (a.refl _)) e)

#print axioms along
#print axioms write
#print axioms relabel
end Write
