/-!
# Story-time ordering

Formal counterpart of `engine/timeline/ordering.py`.

## Definitions
* `Fact`        : an explicit claim "event `a` happens before event `b`" in story time.
* `Before facts`: the "happens before" relation *derivable* from a list of facts,
                  either directly or by chaining (transitivity).
* `Respects`    : a story-time assignment (each event gets a number) that agrees
                  with every fact.

## Assumption
Story time is modelled as natural numbers with strict `<`. We do not claim the
films give exact times; we only ask whether *some* consistent assignment exists.

## Results
* `before_sound`              : every derived ordering is honoured by any
                                assignment that respects the facts.
* `cycle_means_inconsistent`  : if the facts imply `a` happens before `a`, no
                                consistent assignment exists. This is the formal
                                justification for the Python engine rejecting
                                cyclic timelines as an *impossible event ordering*.
-/

namespace Drishyam

abbrev EventId := String

/-- `(a, b)` means "event `a` happens before event `b`" in story time. -/
abbrev Fact := EventId × EventId

/-- Orderings derivable from `facts`. -/
inductive Before (facts : List Fact) : EventId → EventId → Prop where
  | fact {a b : EventId} : (a, b) ∈ facts → Before facts a b
  | trans {a b c : EventId} : Before facts a b → Before facts b c → Before facts a c

/-- `time` assigns every event a story-time position consistent with all facts. -/
def Respects (facts : List Fact) (time : EventId → Nat) : Prop :=
  ∀ a b, (a, b) ∈ facts → time a < time b

/-- Precondition: `time` respects `facts`. Conclusion: every derivable
ordering `a` before `b` gives `time a < time b`. -/
theorem before_sound {facts : List Fact} {time : EventId → Nat}
    (hresp : Respects facts time) {a b : EventId} (hab : Before facts a b) :
    time a < time b := by
  induction hab with
  | fact hmem => exact hresp _ _ hmem
  | trans _ _ ih₁ ih₂ => exact Nat.lt_trans ih₁ ih₂

/-- Precondition: the facts imply `a` happens before itself.
Conclusion: no story-time assignment can satisfy all facts. -/
theorem cycle_means_inconsistent {facts : List Fact} {a : EventId}
    (hcycle : Before facts a a) :
    ¬ ∃ time, Respects facts time := by
  intro ⟨time, hresp⟩
  exact Nat.lt_irrefl _ (before_sound hresp hcycle)

/-! ## Worked examples (abstract events, not movie facts) -/

/-- e1 → e2 → e3 lets us derive e1 before e3. -/
example : Before [("e1", "e2"), ("e2", "e3")] "e1" "e3" :=
  .trans (b := "e2") (.fact (by simp)) (.fact (by simp))

/-- An injected contradiction (e1 before e2 and e2 before e1) is inconsistent. -/
example : ¬ ∃ time, Respects [("e1", "e2"), ("e2", "e1")] time :=
  cycle_means_inconsistent (a := "e1") (.trans (b := "e2") (.fact (by simp)) (.fact (by simp)))

end Drishyam
