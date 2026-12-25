# Formal rules

Each rule is stated in plain language, then proved in Lean 4. A rule says
nothing about the films by itself. It applies to film data only through
explicitly stated assumptions, which are listed with each application.

To check every proof:

```powershell
cd lean
lake build
```

The build fails on any error or unfinished proof (`sorry`).

## R1: Story-time ordering cannot loop

**File:** [`lean/Drishyam/Timeline.lean`](../lean/Drishyam/Timeline.lean)

- **Definitions:** a fact `(a, b)` means "event `a` happens before event `b`".
  `Before facts a b` is any ordering derivable by chaining facts.
- **Assumption:** story time can be modelled as natural numbers ordered by `<`.
- **Theorems:**
  - `before_sound`: every derived ordering holds in any timeline that respects
    the facts.
  - `cycle_means_inconsistent`: if the facts imply that an event happens before
    itself, no consistent timeline exists.
- **Used by:** the Python checker, which rejects datasets whose `preceded_by`
  facts form a loop.

## R2: Character knowledge (rules K1-K3)

**Files:** [`lean/Drishyam/Knowledge.lean`](../lean/Drishyam/Knowledge.lean),
checked in Python by
[`engine/knowledge/analysis.py`](../engine/knowledge/analysis.py).

- **K1 (knowledge is true belief):** a character *knows* a proposition at an
  event only if they believe it and it is true then. Lean: `Knows`,
  `knows_true`, `false_belief_not_knowledge`.
- **K2 (no acting before learning):** an event that requires a belief must come
  after the event where the character acquired it.
- **K3 (knowledge has an origin):** a witness or participant must be present at
  the event; someone who was `told` must have been told by a character who held
  the belief strictly earlier. `inferred` beliefs count as first-hand, so
  reviewers should check the reasoning behind them.
- **Main theorem:** `origin_exists`. If every belief satisfies K3, then every
  belief traces back, through a finite chain of tellers, to a first-hand belief
  about the same proposition held no later. Proved by strong induction on story
  time.
- **Assumption:** story time is a function `time : Event → Nat`. By
  `before_sound` (R1), this respects all `preceded_by` facts, so "strictly
  earlier" in Lean matches `happens_before` in Python.
- **Trust:** `origin_exists` uses Lean's standard axiom `Classical.choice`,
  which mainstream mathematics accepts. It adds no assumptions of our own.
  `false_belief_not_knowledge` uses no axioms.
- **Python behaviour:** K2 and K3 violations are reported by
  `scripts/run_analysis.py` as **issues to review**, not rejected as invalid
  data, because a violation might be a genuine plot hole.

## R3: Evidence and testimony (rules E1-E4)

**Files:** [`lean/Drishyam/Evidence.lean`](../lean/Drishyam/Evidence.lean),
checked in Python by
[`engine/evidence/analysis.py`](../engine/evidence/analysis.py).

- **E1 (false statement):** a statement is false if what it asserts is false
  at the start of its event.
- **E2 (lie vs honest mistake):** a false statement is a *lie* if the speaker
  already believes a proposition incompatible with it, and an *honest mistake*
  if the speaker believes what they say. Otherwise the speaker's belief is not
  recorded and the engine does not guess.
- **E3 (misleading evidence):** evidence presented as supporting a false
  proposition is misleading, whether the item is genuine or fabricated.
- **E4 (evidence timing):** evidence cannot be discovered before it was created.
- **Theorems:**
  - `knower_lie_is_false`: a lie told by a speaker who *knows* the
    incompatible fact always asserts something false.
  - `honest_mistake_is_false_belief`: an honest mistake is never knowledge.
  - `no_knowing_incompatible`: nobody can know two incompatible propositions.
- **Trust:** none of these theorems depends on any axioms.
- **Python behaviour:** E1-E3 describe the story (characters lie, evidence
  misleads) and are printed as a report. Only E4 violations are reported as
  issues, because they may be genuine plot holes.

## R4: Checks on the real Drishyam (2015) data

**File:** [`lean/Drishyam/Data/Drishyam1.lean`](../lean/Drishyam/Data/Drishyam1.lean),
**generated** by [`scripts/generate_lean.py`](../scripts/generate_lean.py) from
the reviewed data. Do not edit it by hand.

The rules above are general. This file applies them to the actual dataset.
Python *finds* each justification (a chain of `preceded_by` facts), and Lean
*re-checks* it. A forged step, such as a story-order fact that is not in the
data, makes the build fail.

- `story_order_consistent`: some story-time assignment satisfies every recorded
  fact. With `cycle_means_inconsistent` (R1) this gives
  `no_event_before_itself`.
- `all_explained`: rule K3 holds for every recorded belief **in every timeline
  consistent with the facts**, not just in one chosen timeline. Each "told" link
  carries an explicit chain showing the teller held the belief earlier.
- `every_belief_has_origin`: by `origin_exists` (R2), every belief traces back
  to a first-hand one.
- `k2_<event>_<character>`: each belief an event requires was acquired strictly
  before that event (rule K2).
- **Trust:** `no_event_before_itself` uses no axioms. The others use Lean's
  standard axioms `propext`, `Classical.choice` and `Quot.sound`, introduced by
  the `simp` tactic. These add no assumptions of our own.
- **Keeping it current:** after any change to `data/`, run
  `python scripts/generate_lean.py`. GitHub's automatic checks run
  `generate_lean.py --check` and fail if the file is out of date.

## R5: A stated weekday must match the calendar

**File:** [`lean/Drishyam/Calendar.lean`](../lean/Drishyam/Calendar.lean)

- **Definitions:** `weekday d` counts days since 1 January of year 1.
  `MatchesCalendar d w` means the claim "date `d` was a `w`" agrees with that
  count.
- **Assumptions:** the proleptic Gregorian calendar, and that 1 January of year
  1 was a Monday (the same convention as Python's `datetime` and ISO 8601).
- **Safeguard:** the file checks `weekday` against well-known dates, including
  a century leap year. These were cross-checked with Python's `datetime`.
- **Theorem:** `weekday_unique`: a date matches at most one weekday.

### Application: Drishyam (2015)

- **Preconditions, confirmed by a human reviewer who watched the film** (see
  [research notes](research/drishyam_1.md)). Timestamps refer to the reference version:
  1. At 1:24:00-1:27:00, Anju says the day after 2 October (the Gandhi Jayanti
     holiday) was a Sunday. The checked claim is "3 October was a Sunday".
  2. At 2:20:55, a TV news broadcast in the film is dated 6 December 2014.
- **Theorems:**
  - `drishyam_1_weekday_claim_inconsistent`: 3 October 2014 was not a Sunday;
    it was a Friday (`drishyam1ClaimDate_is_friday`).
  - `drishyam_1_weekday_claim_inconsistent_2013_or_2014`: the claim fails for
    2013 as well, so the result does not depend on how long the investigation
    lasted before the December 2014 broadcast.
- **Trust:** `#print axioms` reports that neither proof depends on any axioms.
  They are checked by Lean's kernel evaluating the calendar computation
  (`decide`), not by compiled code (`native_decide`).
- **Status:** Finding **F-001**, classified as a **FORMAL VIOLATION**. Both
  preconditions have been checked by one reviewer with screen timestamps; a
  second independent review is recommended.
