/-!
# Calendar weekdays

Checks claims of the form "date D was weekday W" against the calendar.

## Definitions
* `Date`        : a year, month and day.
* `Date.Valid`  : the month is 1-12 and the day exists in that month.
* `weekday`     : the weekday of a date, computed by counting days since
                  1 January of year 1.
* `MatchesCalendar d w` : the claim "date `d` was a `w`" agrees with the calendar.

## Assumptions
* The proleptic Gregorian calendar: today's leap-year rules applied to every year.
* 1 January of year 1 was a Monday under that calendar. This is the same
  convention used by Python's `datetime` and ISO 8601.

The `example`s below check `weekday` against well-known dates, so that a bug in
the day counting would make the build fail.

## Results
* `weekday_unique`         : a date matches at most one weekday.
* `drishyam_1_weekday_claim_inconsistent` : under the stated assumptions, the
  claim that 3 October 2014 was a Sunday does not match the calendar.

All proofs use `decide`: Lean's kernel evaluates the computation itself. We do
not use `native_decide`, which would add trust in compiled code.
-/

namespace Drishyam

inductive Weekday where
  | monday | tuesday | wednesday | thursday | friday | saturday | sunday
  deriving DecidableEq, Repr

/-- `0 ↦ monday`, `1 ↦ tuesday`, ..., wrapping every 7. -/
def Weekday.ofIndex (n : Nat) : Weekday :=
  match n % 7 with
  | 0 => .monday
  | 1 => .tuesday
  | 2 => .wednesday
  | 3 => .thursday
  | 4 => .friday
  | 5 => .saturday
  | _ => .sunday

structure Date where
  year : Nat
  month : Nat
  day : Nat
  deriving DecidableEq, Repr

def isLeapYear (y : Nat) : Bool :=
  (y % 4 == 0 && y % 100 != 0) || y % 400 == 0

def daysInMonth (y m : Nat) : Nat :=
  match m with
  | 2 => if isLeapYear y then 29 else 28
  | 4 | 6 | 9 | 11 => 30
  | _ => 31

def Date.Valid (d : Date) : Prop :=
  1 ≤ d.year ∧ 1 ≤ d.month ∧ d.month ≤ 12 ∧ 1 ≤ d.day ∧ d.day ≤ daysInMonth d.year d.month

instance (d : Date) : Decidable d.Valid := by
  unfold Date.Valid; exact inferInstance

/-- Days in all years before year `y` (years start at 1). -/
def daysBeforeYear (y : Nat) : Nat :=
  let p := y - 1
  365 * p + p / 4 - p / 100 + p / 400

/-- Days in months `1 .. m-1` of year `y`. -/
def daysBeforeMonth (y m : Nat) : Nat :=
  ((List.range (m - 1)).map (fun i => daysInMonth y (i + 1))).sum

/-- Days elapsed since 1 January of year 1 (which has number 0). -/
def Date.dayNumber (d : Date) : Nat :=
  daysBeforeYear d.year + daysBeforeMonth d.year d.month + (d.day - 1)

/-- Assumes 1 January of year 1 was a Monday (see module docs). -/
def weekday (d : Date) : Weekday :=
  Weekday.ofIndex d.dayNumber

def MatchesCalendar (d : Date) (w : Weekday) : Prop :=
  weekday d = w

instance (d : Date) (w : Weekday) : Decidable (MatchesCalendar d w) := by
  unfold MatchesCalendar; exact inferInstance

/-- A date cannot match two different weekdays. -/
theorem weekday_unique {d : Date} {w₁ w₂ : Weekday}
    (h₁ : MatchesCalendar d w₁) (h₂ : MatchesCalendar d w₂) : w₁ = w₂ :=
  h₁.symm.trans h₂

/-! ## Checks against well-known dates (cross-checked with Python's `datetime`) -/

example : weekday ⟨1, 1, 1⟩ = .monday := by decide       -- the assumed anchor
example : weekday ⟨2000, 1, 1⟩ = .saturday := by decide   -- century leap year
example : weekday ⟨2000, 3, 1⟩ = .wednesday := by decide  -- day after 29 Feb 2000
example : weekday ⟨2015, 7, 31⟩ = .friday := by decide    -- Drishyam's release date
example : (⟨2015, 2, 29⟩ : Date).Valid → False := by decide  -- 2015 was not a leap year

/-! ## Drishyam (2015): the weekday of 3 October

Assumptions, both confirmed by a human reviewer who watched the film (see
`docs/research/drishyam_1.md`). Timestamps refer to the reference version:
1. At 1:24:00-1:27:00, after the principal notes that 2 October was a holiday
   (Gandhi Jayanti), Anju says the next day was a Sunday. The claim checked here
   is therefore "3 October was a Sunday".
2. At 2:20:55, a TV news broadcast reporting Gaitonde's suspension is dated
   6 December 2014. The October in question is therefore in 2014, or at the
   earliest in 2013.
-/

def drishyam1ClaimDate : Date := ⟨2014, 10, 3⟩

theorem drishyam1ClaimDate_valid : drishyam1ClaimDate.Valid := by decide

theorem drishyam1ClaimDate_is_friday : weekday drishyam1ClaimDate = .friday := by decide

/-- The claim "3 October 2014 was a Sunday" does not match the calendar. -/
theorem drishyam_1_weekday_claim_inconsistent :
    ¬ MatchesCalendar drishyam1ClaimDate .sunday := by decide

/-- The claim also fails if the October were in the year before the broadcast,
so the result does not depend on how long the investigation lasted. -/
theorem drishyam_1_weekday_claim_inconsistent_2013_or_2014 :
    ∀ y ∈ [2013, 2014], ¬ MatchesCalendar ⟨y, 10, 3⟩ .sunday := by decide

/-- For contrast: in 2010 the same claim would have been consistent. -/
example : MatchesCalendar ⟨2010, 10, 3⟩ .sunday := by decide

end Drishyam
