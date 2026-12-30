import Init

/-! One charge comparison on a continuous time axis. Only the tabulated
quantities are integers. The real instance and the analytic reductions
are on paper. Units are ps, micro-fC and micro-mA. -/
namespace Write

abbrev Face := Fin 24
abbrev Level := Face → Int
structure Layer where
  k : Level
  h : Level
  peak : Level

def Layer.Pass (c : Layer) (rate : Int) : Prop :=
  ∀ i, c.h i ≤ c.k i ∧ c.peak i + rate + (c.k i - c.h i) ≤ -50

structure Tile where
  lo : Level
  hi : Level
  flow : Level
  hLow : Int
  lHigh : Int

def Tile.kept (r : Tile) (cap : Int) (k : Level) : Prop :=
  ∀ i, r.lo i ≤ k i + cap

def Bit (r : Tile) : Prop := 500 < r.hLow ∧ r.lHigh < 500

structure Axis (R : Type) [LE R] [Add R] where
  z : Int → R
  mul : Int → R → R
  refl : ∀ x : R, x ≤ x
  trans : ∀ {x y w : R}, x ≤ y → y ≤ w → x ≤ w
  total : ∀ x y : R, x ≤ y ∨ y ≤ x
  reflect : ∀ {i j}, z i ≤ z j → i ≤ j
  mono : ∀ {i j}, i ≤ j → z i ≤ z j
  plus : ∀ i j, z i + z j = z (i+j)
  add : ∀ {a b c d : R}, a ≤ b → c ≤ d → a+c ≤ b+d
  cancel : ∀ {a b c : R}, a+c ≤ b+c → a ≤ b
  comm : ∀ a b : R, a+b = b+a
  assoc : ∀ a b c : R, (a+b)+c = a+(b+c)
  zero : ∀ a : R, a + z 0 = a
  distrib : ∀ i j d, mul i d + mul j d = mul (i+j) d
  nonpos : ∀ {i d}, i ≤ 0 → z 0 ≤ d → mul i d ≤ z 0

variable {R : Type} [LE R] [Add R] {a : Axis R}

theorem Axis.swap (d : Axis R) (x y w : R) : x+y+w = x+w+y := by
  rw [d.assoc, d.comm y w, ← d.assoc]

/-- A contact at t and a strictly earlier s. Q is the face projection.
The line rises backwards by v times the elapsed time. -/
theorem noTouch {qS qT mS mT kS kT dt : R} {u v : Int}
    (dur : a.z 0 ≤ dt) (rate : u+v ≤ -50)
    (left : ¬ kS + mS ≤ qS) (right : kT + mT ≤ qT)
    (move : kS = kT + a.mul v dt)
    (flow : qT + mS ≤ qS + mT + a.mul u dt) : False := by
  have h := a.trans (a.add right (a.refl mS)) flow
  rw [a.swap kT, a.swap qS] at h
  have s := a.add (a.cancel h) (a.refl (a.mul v dt))
  rw [a.swap kT, ← move, a.assoc qS, a.distrib] at s
  have c := a.add (a.refl qS) (a.nonpos (show u+v ≤ 0 by omega) dur)
  rw [a.zero] at c
  exact left (a.trans s c)

/-- A finite union of sets with minima has a minimum if nonempty. -/
private theorem firstOfList (d : Axis R) (bad : Face → R → Prop)
    (minima : ∀ i, (∃ t, bad i t) → ∃ t, bad i t ∧ ∀ s, bad i s → t ≤ s)
    (ids : List Face) (hit : ∃ i, i ∈ ids ∧ ∃ t, bad i t) :
    ∃ i, i ∈ ids ∧ ∃ t, bad i t ∧ ∀ j, j ∈ ids → ∀ s, bad j s → t ≤ s := by
  induction ids with
  | nil => simp at hit
  | cons i ids ih =>
    by_cases hi : ∃ t, bad i t
    · obtain ⟨t, ht, lt⟩ := minima i hi
      by_cases hj : ∃ j, j ∈ ids ∧ ∃ t, bad j t
      · obtain ⟨j, jmem, s, hs, ls⟩ := ih hj
        rcases d.total t s with ts | st
        · refine ⟨i, .head _, t, ht, ?_⟩
          intro k hk w hw
          rcases List.mem_cons.mp hk with rfl | hm
          · exact lt w hw
          · exact d.trans ts (ls k hm w hw)
        · refine ⟨j, .tail _ jmem, s, hs, ?_⟩
          intro k hk w hw
          rcases List.mem_cons.mp hk with rfl | hm
          · exact d.trans st (lt w hw)
          · exact ls k hm w hw
      · refine ⟨i, .head _, t, ht, ?_⟩
        intro k hk w hw
        rcases List.mem_cons.mp hk with rfl | hm
        · exact lt w hw
        · exact False.elim (hj ⟨k,hm,w,hw⟩)
    · obtain ⟨j, jm, t, ht⟩ := hit
      rcases List.mem_cons.mp jm with rfl | hm
      · exact False.elim (hi ⟨t,ht⟩)
      obtain ⟨k,km,s,hs,ls⟩ := ih ⟨j,hm,t,ht⟩
      refine ⟨k, .tail _ km, s, hs, ?_⟩
      intro l hl w hw
      rcases List.mem_cons.mp hl with rfl | h
      · exact False.elim (hi ⟨w,hw⟩)
      · exact ls l h w hw

structure State (R : Type) where
  q : Face → R
  mem : Face → R

def Inside (a : Axis R) (k : Level) (x : State R) : Prop :=
  ∀ i, ¬ a.z (k i) + x.mem i ≤ x.q i

theorem enlarge {k h : Level} {x : State R} (hx : Inside a k x)
    (kh : ∀ i, k i ≤ h i) : Inside a h x := by
  intro i e
  exact hx i (a.trans (a.add (a.mono (kh i)) (a.refl _)) e)

/-- A closed time interval. A point is a contact if Q reaches its moving
line plus history. Only scalar first attainment is an analytic input. -/
structure Segment (a : Axis R) (c : Layer) (cap rate : Int) where
  start : R
  stop : R
  dom : R → Prop
  initial : dom start
  final : dom stop
  x : R → State R
  line : R → Face → R
  occurs : R → Tile → Prop
  beginLevel : ∀ i, line start i = a.z (c.k i)
  endLevel : ∀ i, line stop i = a.z (c.h i)
  levels : ∀ t, dom t → ∀ i, a.z (c.h i) ≤ line t i ∧ line t i ≤ a.z (c.k i)
  history : ∀ t, dom t → ∀ i, a.z 0 ≤ (x t).mem i ∧ (x t).mem i ≤ a.z cap
  cover : ∀ t, dom t → ∃ r, occurs t r
  charge : ∀ t, dom t → ∀ r, occurs t r → ∀ i,
    a.z (r.lo i) ≤ (x t).q i ∧ (x t).q i ≤ a.z (r.hi i)
  first : ∀ i, (¬ line start i + (x start).mem i ≤ (x start).q i) →
    (∃ t, dom t ∧ line t i + (x t).mem i ≤ (x t).q i) →
    ∃ t, dom t ∧ line t i + (x t).mem i ≤ (x t).q i ∧
      (∀ s, dom s → line s i + (x s).mem i ≤ (x s).q i → t ≤ s) ∧
      (∀ s, dom s → s ≤ t → (x s).q i ≤ line s i + (x s).mem i)
  before : ∀ i t U, dom t → t ≠ start →
    (∀ r, occurs t r → r.flow i ≤ U) →
    ∃ s dt, dom s ∧ (¬ t ≤ s) ∧ a.z 0 ≤ dt ∧
      line s i = line t i + a.mul (c.k i - c.h i) dt ∧
      (x t).q i + (x s).mem i ≤ (x s).q i + (x t).mem i + a.mul (U+rate) dt

variable {c : Layer} {cap rate : Int}

namespace Segment
variable (s : Segment a c cap rate)

/-- The finite ledger supplies a ceiling for every possible touching tile. -/
def Audit : Prop := ∀ t, s.dom t → ∀ r, s.occurs t r → r.kept cap c.k →
  ∀ i, c.h i ≤ r.hi i → r.flow i ≤ c.peak i

def Below (t : R) : Prop := ∀ i, ¬ s.line t i + (s.x t).mem i ≤ (s.x t).q i

theorem keep {t : R} (ht : s.dom t)
    (h : ∀ i, (s.x t).q i ≤ s.line t i + (s.x t).mem i)
    {r : Tile} (hr : s.occurs t r) : r.kept cap c.k := by
  intro i
  apply a.reflect
  rw [← a.plus]
  exact a.trans (s.charge t ht r hr i).1
    (a.trans (h i) (a.add (s.levels t ht i).2 (s.history t ht i).2))

theorem barrier (pass : c.Pass rate) (audit : s.Audit)
    (init : Inside a c.k (s.x s.start)) : ∀ t, s.dom t → s.Below t := by
  let bad := fun i t => s.dom t ∧ s.line t i + (s.x t).mem i ≤ (s.x t).q i
  have first := fun i => s.first i (by rw [s.beginLevel]; exact init i)
  have least : ∀ i, (∃ t, bad i t) → ∃ t, bad i t ∧ ∀ u, bad i u → t ≤ u := by
    intro i e
    obtain ⟨t,ht,hit,m,_⟩ := first i e
    exact ⟨t,⟨ht,hit⟩,fun u hu => m u hu.1 hu.2⟩
  have mem : ∀ i : Face, i ∈ List.finRange 24 := by
    intro i
    unfold List.finRange
    exact List.mem_ofFn.mpr ⟨i, rfl⟩
  intro v hv j hj
  obtain ⟨i,_,t,⟨ht,hit⟩,mini⟩ := firstOfList a bad least (List.finRange 24)
    ⟨j,mem j,v,hv,hj⟩
  have ne : t ≠ s.start := by
    intro e
    rw [e,s.beginLevel] at hit
    exact init i hit
  have closed : ∀ k, (s.x t).q k ≤ s.line t k + (s.x t).mem k := by
    intro k
    rcases a.total ((s.x t).q k) (s.line t k + (s.x t).mem k) with ok | e
    · exact ok
    obtain ⟨w,hw,hitw,_,bound⟩ := first k ⟨t,ht,e⟩
    exact bound t ht (mini k (mem k) w ⟨hw,hitw⟩)
  have bound : ∀ r, s.occurs t r → r.flow i ≤ c.peak i := by
    intro r hr
    apply audit t ht r hr (s.keep ht closed hr) i
    apply a.reflect
    have lo := a.add (s.levels t ht i).1 (s.history t ht i).1
    rw [a.zero] at lo
    exact a.trans lo (a.trans hit (s.charge t ht r hr i).2)
  obtain ⟨u,dt,hu,lt,hd,move,flow⟩ := s.before i t (c.peak i) ht ne bound
  have left : ¬ s.line u i + (s.x u).mem i ≤ (s.x u).q i :=
    fun e => lt (mini i (mem i) u ⟨hu,e⟩)
  exact noTouch hd (pass i).2 left hit move flow

theorem transfer (pass : c.Pass rate) (audit : s.Audit)
    (init : Inside a c.k (s.x s.start)) : Inside a c.h (s.x s.stop) := by
  intro i
  have b := s.barrier pass audit init s.stop s.final i
  rw [s.endLevel] at b
  exact b

theorem storage (pass : c.Pass rate) (audit : s.Audit)
    (init : Inside a c.k (s.x s.start))
    (readout : ∀ t, s.dom t → ∀ r, s.occurs t r → r.kept cap c.k → Bit r)
    (t : R) (ht : s.dom t) : ∃ r, s.occurs t r ∧ Bit r := by
  obtain ⟨r,hr⟩ := s.cover t ht
  have b := s.barrier pass audit init t ht
  have h := fun i => (a.total ((s.x t).q i) (s.line t i + (s.x t).mem i)).resolve_right (b i)
  exact ⟨r,hr,readout t ht r hr (s.keep ht h hr)⟩

end Segment
#print axioms noTouch
#print axioms Segment.barrier
#print axioms Segment.storage
end Write
