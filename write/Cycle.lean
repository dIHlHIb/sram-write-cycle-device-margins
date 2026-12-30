import CoolB

namespace Write.Instance
variable {R : Type} [LE R] [Add R] {a : Axis R}

/-- The new desired bit may be the stored bit or its complement. -/
def Label (oldState newState : State R) : Prop :=
  newState = oldState ∨ ((∀ i, newState.q i = oldState.q (partner i)) ∧
                        (∀ i, newState.mem i = oldState.mem (partner i)))

theorem enter {x y : State R} (storedBit : Inside a idle x) (rename : Label x y) :
    Inside a outer y := by
  have m := enlarge storedBit storedReady
  rcases rename with rfl | ⟨q,h⟩
  · exact enlarge m reuse
  · exact relabel partner exchanged q h m

/-- A selected row. The plateau steps and the subsequent WL-off steps
are tied to particular ledgers. The middle state includes both memories.
The last segment may extend idle arbitrarily. -/
structure Cycle (a : Axis R) where
  setup : Segment a free 50000 5000
  fall : Segment a stored 50000 5000
  rest : Segment a quiet 50000 5000
  middle : State R
  drive : Path a (setup.x setup.stop) steps (fall.x fall.start)
  early : Path a (fall.x fall.stop) partA middle
  late : Path a middle partB (rest.x rest.start)
  setupAudit : setup.Audit
  fallAudit : fall.Audit
  restAudit : rest.Audit
  fallCover : ∀ t, fall.dom t → ∀ r, fall.occurs t r → r.kept 50000 memory → after.Covers r
  restCover : ∀ t, rest.dom t → ∀ r, rest.occurs t r → r.kept 50000 idle → idleBand.Covers r

def Cycle.out (c : Cycle a) := c.rest.x c.rest.stop

def Cycle.correct (c : Cycle a) : Prop :=
  (∀ t, c.fall.dom t → ∃ r, c.fall.occurs t r ∧ Bit r) ∧
  (∀ t, c.rest.dom t → ∃ r, c.rest.occurs t r ∧ Bit r)

theorem cycle (c : Cycle a) {x : State R} (ready : Inside a idle x)
    (join : Label x (c.setup.x c.setup.start)) :
    Inside a idle c.out ∧ c.correct := by
  have init := c.setup.transfer opening c.setupAudit (enter ready join)
  obtain ⟨d,observed⟩ := result init c.fall c.drive c.fallAudit c.fallCover
  have atMid := along c.early checksCoolA d
  have lastIdle := along c.late checksCoolB atMid
  exact ⟨c.rest.transfer idlePass c.restAudit lastIdle,observed,
    protectedBit c.rest idlePass c.restAudit lastIdle idleSign c.restCover⟩

/-- Induction at the exact same state, without assigning fresh history. -/
theorem repeated (run : Nat → Cycle a) (state : Nat → State R)
    (first : Inside a idle (state 0))
    (labels : ∀ j, Label (state j) ((run j).setup.x (run j).setup.start))
    (link : ∀ j, state (j+1) = (run j).out) (n : Nat) :
    Inside a idle (state n) ∧ (run n).correct := by
  have inductionStep (m : Nat) : Inside a idle (state m) := by
    induction m with
    | zero => exact first
    | succ j ih =>
      rw [link]
      exact (cycle (run j) ih (labels j)).1
  exact ⟨inductionStep n, (cycle (run n) (inductionStep n) (labels n)).2⟩

theorem offRow (s : Segment a quiet 50000 5000)
    (ready : Inside a idle (s.x s.start)) (audit : s.Audit)
    (cover : ∀ t, s.dom t → ∀ r, s.occurs t r → r.kept 50000 idle → idleBand.Covers r) :
    Inside a idle (s.x s.stop) ∧ ∀ t, s.dom t → ∃ r, s.occurs t r ∧ Bit r :=
  ⟨s.transfer idlePass audit ready, protectedBit s idlePass audit ready idleSign cover⟩

#print axioms repeated
#print axioms offRow
end Write.Instance
