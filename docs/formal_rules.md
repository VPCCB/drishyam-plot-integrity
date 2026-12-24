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

## R2: A stated weekday must match the calendar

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
