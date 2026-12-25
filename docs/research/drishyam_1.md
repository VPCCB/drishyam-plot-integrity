# Research notes: Drishyam (2015)

These notes support the records in [`data/`](../../data). They began as online
research. All events, mental states, evidence and statements have since been confirmed by a human who
has watched the film (see the review log).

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
| Weekday of 2-3 October | Sources call 3 October a Sunday (transcript, English Wikipedia). | **Reviewed:** at 1:24:00-1:27:00 Anju says the day after 2 October was a Sunday. See the candidate below. |
| Location of the ATM | Panaji (English Wikipedia) or Taligaon (the transcript) | **Reviewed:** Taligaon (`d1_ev_25`). |

## Finding F-001: the weekday of 3 October

This finding is recorded in [`data/findings.json`](../../data/findings.json)
and appears in the consistency report (`scripts/generate_report.py`).

- **Classification:** FORMAL VIOLATION, under the assumptions below.
- **Review status:** both preconditions were checked against the film by one
  reviewer, with screen timestamps. A second independent review is recommended
  before the finding is presented as settled.

- **Statement in the film** (`d1_ev_27`, reference version 1:24:00-1:27:00):
  the principal says 2 October was a holiday for Gandhi Jayanti. Anju agrees
  and says the next day was a Sunday, which is why the family made the plan.
  The checked claim is therefore **"3 October was a Sunday"**. The Gandhi
  Jayanti holiday is always 2 October, so that part is consistent in any year.
- **Story year** (`d1_ev_28`, reference version 2:20:55): a TV news broadcast
  reporting Gaitonde's suspension is dated **6 December 2014**. The reviewer
  also reports that newspapers in the film carry 2014. Sequel material agrees:
  the *Drishyam 2* Wikipedia article and the promotional bills are dated 2014.
- **Calendar fact:** 3 October 2014 was a **Friday**, and 3 October 2013 was a
  Thursday. This was computed with Python's `datetime` and is proved in Lean;
  see [`lean/Drishyam/Calendar.lean`](../../lean/Drishyam/Calendar.lean). The
  claim would fit 2010, when 3 October was a Sunday.
- **Formal rule involved:** a stated weekday must match the calendar weekday of
  the stated date in the story year.
- **Lean theorems:** `drishyam_1_weekday_claim_inconsistent` (2014) and
  `drishyam_1_weekday_claim_inconsistent_2013_or_2014`. Neither depends on any
  axioms.
- **Scope:** both the weekday and the year come from the 2015 film itself, so
  this is an inconsistency **within one film**, not a cross-film issue.
- **Possible alternative explanations:**
  1. The statement comes from a character, Anju, while she gives the family's
     coached alibi. In-world she could be mistaken or lying. This is unlikely to
     be intended: the weekday is easy to check, and nobody in the film
     challenges it.
  2. The film's world may simply not follow the real calendar (a deliberate or
     accidental artistic choice). This explains the mismatch but does not remove it.
  3. The Hindi remake may have kept the date details of the 2013 Malayalam
     original. The Malayalam continuity is out of scope; this is noted only as a
     possible cause, not as evidence.
  4. The October could belong to an earlier year than the December broadcast.
     The Lean proof covers 2013 as well, and an investigation lasting more than
     a year would contradict the rest of the plot.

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
| 2026-12-24 | @VPCCB | 1:24:00-1:27:00: the principal says 2 October was a Gandhi Jayanti holiday; Anju says the next day was a Sunday, which is why the family made the plan | `d1_ev_27` |
| 2026-12-24 | @VPCCB | Screenshot at 2:20:55: a TV news broadcast dated 6 December 2014 reports Inspector Gaitonde's suspension. The video's logo reads "Star Studio18". | `d1_ev_28` |
| 2026-12-24 | @VPCCB | The body was moved before the family was taken into custody; Vijay's family does not know the new burial place | `d1_ev_18` (story order), `d1_kn_08` |
| 2026-12-24 | @VPCCB | Bulk review: all remaining draft events confirmed as described. Correction: Gaitonde sees Vijay in Sam's **yellow** car. | `d1_ev_01`, `02`, `05`, `06`, `08`, `10`, `12`-`19`, `21`-`24` |
| 2026-12-24 | @VPCCB | Bulk review: all remaining draft mental states confirmed, including Vijay learning from Nandini and Gaitonde learning from Anu | `d1_kn_01`-`07`, `09`-`11` |
| 2026-12-24 | @VPCCB | Sam died on the night of 2 October | `d1_ev_03` (description) |
| 2026-12-24 | @VPCCB | Meera talks to the bus conductor, then asks for the ATM CCTV footage; the animal's origin is not shown; the SIM-on-truck trail is fabricated | `d1_ev_29`, `d1_evd_atm_cctv`, `d1_evd_skeleton`, `d1_evd_sim_truck` |
| 2026-12-24 | @VPCCB | Bulk review of beliefs, evidence and statements. Corrections: the bills were shown to Meera, but whether they are genuine is not settled; Sam's car was found by local children swimming and pulled out of the lake by the police. | `d1_kn_12`-`15`, all 5 evidence items, all 7 statements, `d1_ev_30` |
| 2026-12-24 | @VPCCB | Claimed plot holes: no scene shows Meera learning Vijay's schooling; Meera first suspects the family because their statements are too consistent under questioning; Meera and Mahesh realise Sam is missing the next day; nobody tells Gaitonde that Vijay has no car | `d1_ev_31`, `d1_ev_32`, `d1_kn_09` (moved to `d1_ev_16`), `d1_ev_14` (description), `C-04`, `C-08`, `C-09`, `C-12` |
| 2026-12-25 | @VPCCB | Meera does refer to Vijay having studied only up to the 4th grade; the consistency report is approved for publication | `d1_ev_32` |

All 28 events are now reviewed. Most film citations still have
`"timestamp": null`; adding timestamps remains useful so that others can check
each event quickly.

Screen timestamps were not provided, so these citations have `"timestamp": null`.

## Knowledge data

[`data/propositions.json`](../../data/propositions.json) and
[`data/knowledge.json`](../../data/knowledge.json) record what characters
believe, derived from the events above. All 11 mental states are reviewed.

What the engine currently derives (`scripts/run_analysis.py`):

| Event | Character | Belief | Derived status |
|---|---|---|---|
| `d1_ev_13` Vijay moves the body | Vijay | the body is in the compost pit | **knows** |
| `d1_ev_19` Anu reveals the burial place | Anu | the body is in the compost pit | **false belief** |
| `d1_ev_20` police dig up the pit | Gaitonde | the body is in the compost pit | **false belief** |

Vijay moved the body (`d1_ev_13`) before the family was taken into custody
(`d1_ev_18`), as confirmed by the reviewer. So when Anu reveals the burial
place, she is acting on a belief that has silently become false. She tells the
truth as she knows it, and it is still wrong.

Other choices to review:

- Vijay conceals the new burial place from everyone: Nandini, Anju, Anu, Meera
  and Mahesh (`d1_kn_08`, reviewed). His family does not know where the body is.
- Meera's suspicions (`d1_kn_09`, `d1_kn_10`) are recorded as `inferred`.
## Evidence and statements

[`data/evidence.json`](../../data/evidence.json) and
[`data/statements.json`](../../data/statements.json) are built from the
reviewed events, and all of them have been reviewed. What the engine derives
(`scripts/run_analysis.py`):

| Statement | Verdict | Why |
|---|---|---|
| Vijay, Nandini, Anju and Anu each give the Panaji alibi (`d1_ev_16`) | **lie** | Each already believes Nandini, Anju and Anu were at home on the night of 2 October |
| Panaji witnesses support the alibi (`d1_ev_17`) | false; belief not recorded | Whether they knowingly lied is unknown, so the engine does not guess |
| Anju: "the next day was a Sunday" (`d1_ev_27`) | false; belief not recorded | See finding F-001 |
| Anu reveals the burial place (`d1_ev_19`) | **honest mistake** | She believes it, but the body has already been moved |

Anu **lies** at the questioning but makes an **honest mistake** at the reveal.
The engine reaches both verdicts from what she believed at each moment.

| Evidence | Genuine? | Misleading? |
|---|---|---|
| Bus tickets, cinema ticket and restaurant bill dated 2-3 October | unknown: the film does not settle it | Yes: supports the false family alibi either way |
| ATM CCTV of Vijay in Taligaon on 3 October | genuine | True about Vijay; misleading about the whole family |
| Phone with Sam's SIM on a truck | fabricated (a staged trail) | Yes: suggests Sam left alive |
| Sam's yellow car in the lake | genuine | Not presented as supporting anything. Found by local children swimming; the police pull it out (`d1_ev_30`). |
| Animal skeleton in the compost pit | genuine | Not presented as supporting anything |

The false claim "the whole family was in Panaji on 2-3 October" is supported by
**7 items**: the bills (authenticity unknown), the genuine ATM footage, 4 lies
and the witnesses' statements.

Resolved by the reviewer:

- Meera obtains the ATM CCTV after talking to the bus conductor (`d1_ev_29`).
  Her reconstruction (`d1_ev_26`) now comes after this in story order.
- Who put the animal in the compost pit, and when, is **unknown**: the film
  does not establish it (`created_at` stays null).
- The phone with Sam's SIM on a truck is recorded as *fabricated*: the trail it
  creates is staged, even though the phone and SIM are real.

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
