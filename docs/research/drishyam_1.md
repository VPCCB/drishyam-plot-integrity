# Research notes: Drishyam (2015)

These notes support the records in [`data/`](../../data). They began as online
research. Records marked `reviewed` have since been confirmed by a human who has
watched the film; the rest are still **draft**.

## How confidence was assigned

| Confidence | Meaning |
|---|---|
| `high` | Checked directly against the film by a human reviewer (see the review log below). |
| `medium` | Two or more independent web sources agree. |
| `low` | A single source, or sources disagree. |

Sources that copy another source do not count as independent. For example,
`src_imr_d1_ending` is based on English Wikipedia.

## Where the sources disagree

| Topic | What sources say | Status |
|---|---|---|
| Animal found in the compost pit | A **dog** (English Wikipedia) or a **calf** (Hindi Wikipedia, Times of India) | **Reviewed:** the film shows only a skeleton, most likely a dog. Kept at `medium` confidence in `d1_ev_20`. |
| When the real Panaji trip happened | The days right after the death (Times of India, German Wikipedia, the transcript); **a week later** (English Wikipedia); or that 2-3 October *was* the real trip (EkSukoon) | **Reviewed:** the film never states exactly when. All three source claims are interpretations (`d1_ev_11`). |
| Why Anju struck Sam | To knock away or break the phone (English and German Wikipedia, The Filmy), or to stop Sam attacking Nandini (Times of India) | **Reviewed:** both. She aimed at the hand holding the phone to protect Nandini; Sam raised his hand and the rod hit his head (`d1_ev_04`). |
| Who struck Sam | Every source read says Anju. One IMDb user summary (seen only in a search snippet) says Nandini. | **Reviewed:** Anju (`d1_ev_04`). |
| Weekday of 2-3 October | Sources call 3 October a Sunday (transcript, English Wikipedia). | **Reviewed:** the film says 2 October was a Saturday. See the candidate below. |
| Location of the ATM | Panaji (English Wikipedia) or Taligaon (the transcript) | **Reviewed:** Taligaon (`d1_ev_25`). |

## Candidate potential contradiction: the weekday of 2 October

This is a **candidate** for the future consistency engine. It is **not** a
published finding.

- **Statement in the film:** 2 October was a Saturday (confirmed by the reviewer).
- **Story year:** 2014. Newspapers shown in the 2015 film all carry the year
  2014 (confirmed by the reviewer). Sequel material agrees: the *Drishyam 2*
  Wikipedia article and the promotional bills are dated 2014.
- **Calendar fact:** 2 October 2014 was a **Thursday**. This was computed with
  Python's `datetime` and is proved in Lean; see
  [`lean/Drishyam/Calendar.lean`](../../lean/Drishyam/Calendar.lean). Between
  2000 and 2015, 2 October fell on a Saturday only in 2004 and 2010.
- **Formal rule involved:** a stated weekday must match the calendar weekday of
  the stated date in the story year.
- **Scope:** both the weekday and the year come from the 2015 film itself, so
  this is an inconsistency **within one film**, not a cross-film issue.
- **Proposed classification:** FORMAL VIOLATION, under the assumptions above.
  It stays unpublished until screen timestamps for the weekday statement and a
  newspaper are recorded, so that anyone can check it.
- **Possible alternative explanations:**
  1. The film's world may simply not follow the real calendar (a deliberate or
     accidental artistic choice). This explains the mismatch but does not remove it.
  2. The Hindi remake may have kept the date details of the 2013 Malayalam
     original. The Malayalam continuity is out of scope; this is noted only as a
     possible cause, not as evidence.
  3. The newspapers could be from a different time than 2 October. This is
     unlikely to matter: any 2014 date still makes 2 October a Thursday.

## Claims previously kept out of the data

The reviewer confirmed that the film shows all of these. They are now in the
data:

- Sam's car sunk in a lake (`d1_ev_07`).
- Sam's SIM card put in a phone that is placed on a truck (`d1_ev_09`).
- ATM CCTV in Taligaon recording Vijay on 3 October (`d1_ev_25`).
- Meera's reconstruction of the alibi (`d1_ev_26`). It is recorded as *her
  reconstruction*, which she cannot prove.

Still kept out: *Drishyam 2* dating a witness sighting at the construction site
to 3 October 2014. This belongs to the sequel's canon and will be added with
that film.

## Unknowns

- The exact time of Sam's death. If the alibi covers 2-3 October, the death was
  probably the night of 2 October, but no source states this outright.
- When and how Vijay moved the body.
- Whether each Panaji witness knowingly lied or honestly misremembered.

## Human review log

| Date | Reviewer | Confirmed from watching the film | Events |
|---|---|---|---|
| 2026-12-24 | @VPCCB | Sam's threat and demand directed at Nandini; how and why Anju struck Sam; the animal skeleton (most likely a dog); the 2014 setting; car in the lake; SIM on a truck; ATM CCTV; Meera's reconstruction | `d1_ev_03`, `04`, `07`, `09`, `20`, `25`, `26` |
| 2026-12-24 | @VPCCB | The film never states when the real Panaji trip happened; the film says 2 October was a Saturday; the ATM was in Taligaon | `d1_ev_11`, `25` |
| 2026-12-24 | @VPCCB | Newspapers shown in the film all carry the year 2014 | Weekday candidate above |

Screen timestamps were not provided, so these citations have `"timestamp": null`.

## Characters not yet added

- **Jose**, Vijay's assistant, appears in only one source. He has no event in the data yet.
- Minor characters such as Martin, Rane, Prabhu, Sawant and Peter appear only in
  cast lists, with no plot role established.

## Review checklist (for a human who has watched the film)

For each event in `data/events.json`:

1. Is the description accurate and neutral?
2. Add a film citation with its screen timestamp:
   `{"source_id": "src_film_drishyam_1", "timestamp": "H:MM:SS"}`.
3. Settle any disagreement listed above.
4. Then set `"confidence": "high"` and `"review_status": "reviewed"`.
