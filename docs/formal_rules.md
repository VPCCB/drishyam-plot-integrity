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
  [research notes](research/drishyam_1.md)):
  1. At 1:24:00-1:27:00 of the reference version, Anju says the day after
     2 October (the Gandhi Jayanti holiday) was a Sunday. The checked claim is
     "3 October was a Sunday".
  2. The story year is 2014 (newspapers in the film carry that year).
- **Theorem:** `drishyam_1_weekday_claim_inconsistent`: under these
  preconditions, the claim does not match the calendar. 3 October 2014 was a
  Friday (`drishyam1ClaimDate_is_friday`).
- **Trust:** `#print axioms` reports that the proof depends on no axioms. It is
  checked by Lean's kernel evaluating the calendar computation (`decide`), not
  by compiled code (`native_decide`).
- **Status:** a candidate **FORMAL VIOLATION**. It is not yet a published
  finding: the screen timestamp of a 2014 newspaper still needs to be recorded,
  so that anyone can check both preconditions.
