/-!
# Character knowledge

Formal counterpart of `engine/knowledge/analysis.py`.

## Definitions
* `Origin`     : how a belief was acquired. `firstHand` covers witnessing, taking
                 part, or working it out; `toldBy c` means character `c` said so.
* `Belief`     : character `who` holds proposition `what` from event `since`.
* `Explained`  : rule K3 for "told" beliefs: the teller held the same
                 proposition at a strictly earlier story time.
* `Knows`      : rule K1, belief plus truth.

## Assumption
Story time is modelled by a function `time : Event → Nat`. By `before_sound`
in `Timeline.lean`, any story order derived from the data's `preceded_by`
facts is respected by such a function, so "strictly earlier" here matches
`happens_before` in the Python engine.

## Results
* `origin_exists` : if every "told" belief is explained (K3), then every belief
  traces back, through a finite chain of tellers, to a first-hand belief about
  the same proposition held no later. In other words, explained knowledge never
  comes from nowhere.
* `knows_true`    : what a character knows is true (K1). A false belief is never
  knowledge.
-/

namespace Drishyam

inductive Origin (Character : Type) where
  | firstHand
  | toldBy (teller : Character)

structure Belief (Character Prop' Event : Type) where
  who : Character
  what : Prop'
  since : Event
  origin : Origin Character

variable {Character Prop' Event : Type}

/-- Rule K3 for one belief, relative to all recorded `beliefs`. -/
def Explained (beliefs : List (Belief Character Prop' Event)) (time : Event → Nat)
    (b : Belief Character Prop' Event) : Prop :=
  match b.origin with
  | .firstHand => True
  | .toldBy teller =>
      ∃ t ∈ beliefs, t.who = teller ∧ t.what = b.what ∧ time t.since < time b.since

instance [DecidableEq Character] [DecidableEq Prop'] (beliefs : List (Belief Character Prop' Event))
    (time : Event → Nat) (b : Belief Character Prop' Event) : Decidable (Explained beliefs time b) := by
  unfold Explained
  split <;> exact inferInstance

/-- Strong induction on the story time of the belief: each "told" step moves to a
strictly earlier time, so the chain of tellers must end at a first-hand belief. -/
theorem origin_exists (beliefs : List (Belief Character Prop' Event)) (time : Event → Nat)
    (hK3 : ∀ b ∈ beliefs, Explained beliefs time b) :
    ∀ b ∈ beliefs, ∃ r ∈ beliefs,
      r.origin = .firstHand ∧ r.what = b.what ∧ time r.since ≤ time b.since := by
  suffices h : ∀ n, ∀ b ∈ beliefs, time b.since = n → ∃ r ∈ beliefs,
      r.origin = .firstHand ∧ r.what = b.what ∧ time r.since ≤ time b.since from
    fun b hb => h _ b hb rfl
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    intro b hb hn
    have hexp := hK3 b hb
    unfold Explained at hexp
    split at hexp
    · next horigin => exact ⟨b, hb, horigin, rfl, Nat.le_refl _⟩
    · next teller horigin =>
      obtain ⟨t, ht, _, hwhat, hlt⟩ := hexp
      obtain ⟨r, hr, hfirst, hrwhat, hle⟩ := ih (time t.since) (hn ▸ hlt) t ht rfl
      exact ⟨r, hr, hfirst, hrwhat.trans hwhat, Nat.le_of_lt (Nat.lt_of_le_of_lt hle hlt)⟩

/-- Rule K1: a character knows `p` when they believe it and it is true. -/
def Knows (believes : Prop) (isTrue : Prop) : Prop :=
  believes ∧ isTrue

theorem knows_true {believes isTrue : Prop} (h : Knows believes isTrue) : isTrue :=
  h.2

/-- A false belief is never knowledge. -/
theorem false_belief_not_knowledge {believes isTrue : Prop} (hfalse : ¬ isTrue) :
    ¬ Knows believes isTrue :=
  fun h => hfalse h.2

/-! ## Worked example (abstract characters, not movie facts)

X sees something at time 1, tells Y at time 2, and Y tells Z at time 3.
`origin_exists` guarantees Z's belief traces back to X's first-hand one. -/

def exampleBeliefs : List (Belief String String Nat) :=
  [Belief.mk "x" "p" 1 .firstHand, Belief.mk "y" "p" 2 (.toldBy "x"), Belief.mk "z" "p" 3 (.toldBy "y")]

example : ∀ b ∈ exampleBeliefs, Explained exampleBeliefs id b := by
  decide

/-- Injected violation: Y is "told" by X at the same moment X learns it, so K3 fails. -/
example :
    ¬ Explained [Belief.mk "x" "p" 2 .firstHand, Belief.mk "y" "p" 2 (.toldBy "x")] id
      (Belief.mk "y" "p" 2 (.toldBy "x")) := by
  decide

end Drishyam
