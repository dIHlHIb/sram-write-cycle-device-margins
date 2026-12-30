import Sequence

namespace Write
def entries (xs : List Int) : Level := fun i => xs[i.val]?.getD 0

def fits (k h : Level) : Bool :=
  (List.finRange 24).all fun i => decide (k i ≤ h i)

theorem fits_sound {k h : Level} (e : fits k h = true) : Weaker k h := by
  intro i
  have m : i ∈ List.finRange 24 := List.mem_ofFn.mpr ⟨i,rfl⟩
  exact of_decide_eq_true (List.all_eq_true.mp e i m)

def checked (c : Layer) (r : Int) : Bool :=
  (List.finRange 24).all fun i =>
    decide (c.h i ≤ c.k i ∧ c.peak i + r + (c.k i - c.h i) ≤ -50)

theorem sound {c : Layer} {r : Int} (e : checked c r = true) : c.Pass r := by
  intro i
  have m : i ∈ List.finRange 24 := List.mem_ofFn.mpr ⟨i,rfl⟩
  exact of_decide_eq_true (List.all_eq_true.mp e i m)

def accept : Level → List Layer → Level → Bool
  | k, [], h => fits k h
  | k, c :: cs, h => fits k c.k && checked c 5000 && accept c.h cs h

theorem verified {k h : Level} {cs : List Layer} (e : accept k cs h = true) :
    Plan k cs h := by
  induction cs generalizing k with
  | nil => exact .finish (fits_sound e)
  | cons c cs ih =>
    simp only [accept, Bool.and_eq_true] at e
    exact .step (fits_sound e.1.1) (sound e.1.2) (ih e.2)

#print axioms verified
end Write

namespace Write

def partner (i : Face) : Face :=
  ⟨if i.val % 2 = 0 then i.val+1 else i.val-1, by have := i.isLt; split <;> omega⟩

structure Bounds where
  high : Int
  low : Int

def Bounds.Good (b : Bounds) := 500 < b.high ∧ b.low < 500

def Bounds.Covers (b : Bounds) (r : Tile) :=
  b.high ≤ r.hLow ∧ r.lHigh ≤ b.low

theorem Bounds.bit {b : Bounds} {r : Tile} (p : b.Good) (q : b.Covers r) : Bit r :=
  ⟨Int.lt_of_lt_of_le p.1 q.1, Int.lt_of_le_of_lt q.2 p.2⟩

/-- Infer the signs from the numerical extrema for the kept tiles. -/
theorem protectedBit {R : Type} [LE R] [Add R] {a : Axis R}
    {c : Layer} {cap rate : Int} (s : Segment a c cap rate)
    (pass : c.Pass rate) (audit : s.Audit) (init : Inside a c.k (s.x s.start))
    {b : Bounds} (good : b.Good)
    (keep : ∀ t, s.dom t → ∀ r, s.occurs t r → r.kept cap c.k → b.Covers r) :
    ∀ t, s.dom t → ∃ r, s.occurs t r ∧ Bit r :=
  s.storage pass audit init (fun t ht r hr k => Bounds.bit good (keep t ht r hr k))

end Write
