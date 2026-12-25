import Drishyam.Knowledge

/-!
# Evidence and testimony

Formal counterpart of `engine/evidence/analysis.py`.

## Definitions
* `Incompatible p q` : `p` and `q` cannot both be true.
* `Lie`              : the speaker asserts `p` while believing some `q`
                       incompatible with `p` (rule E2).
* `HonestMistake`    : the speaker asserts `p`, believes `p`, and `p` is false.

## Results
* `knower_lie_is_false`    : if the speaker *knows* `q` (rule K1: believes it and
  it is true) and `q` is incompatible with `p`, then `p` is false. A lie told by
  someone who knows the truth always asserts a falsehood.
* `honest_mistake_is_false_belief` : an honest mistake is never knowledge.
* `no_knowing_incompatible` : nobody can know two incompatible propositions, so a
  speaker classified as both lying and sincere must hold a false belief.
-/

namespace Drishyam

def Incompatible (p q : Prop) : Prop :=
  ¬ (p ∧ q)

theorem Incompatible.symm {p q : Prop} (h : Incompatible p q) : Incompatible q p :=
  fun ⟨hq, hp⟩ => h ⟨hp, hq⟩

/-- Rule E2: asserting `p` while believing an incompatible `q`. -/
def Lie (believesQ : Prop) (p q : Prop) : Prop :=
  believesQ ∧ Incompatible p q

def HonestMistake (believesP : Prop) (p : Prop) : Prop :=
  believesP ∧ ¬ p

theorem knower_lie_is_false {believesQ p q : Prop}
    (hlie : Lie believesQ p q) (hknows : Knows believesQ q) : ¬ p :=
  fun hp => hlie.2 ⟨hp, knows_true hknows⟩

theorem honest_mistake_is_false_belief {believesP p : Prop}
    (h : HonestMistake believesP p) : ¬ Knows believesP p :=
  false_belief_not_knowledge h.2

theorem no_knowing_incompatible {bp bq p q : Prop}
    (hp : Knows bp p) (hq : Knows bq q) (hinc : Incompatible p q) : False :=
  hinc ⟨knows_true hp, knows_true hq⟩

end Drishyam
