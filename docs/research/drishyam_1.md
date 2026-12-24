# Research notes: Drishyam (2015)

These notes support the **draft** records in [`data/`](../../data). They come from
online plot summaries, not from watching the film. Nothing here has been checked
against the film yet.

## How confidence was assigned

| Confidence | Meaning |
|---|---|
| `high` | Checked directly against the film. **No record has this yet.** |
| `medium` | Two or more independent web sources agree. |
| `low` | A single source, or sources disagree. |

Sources that copy another source do not count as independent. For example,
`src_imr_d1_ending` is based on English Wikipedia.

## Where the sources disagree

| Topic | What sources say | Affects |
|---|---|---|
| Animal found in the compost pit | A **dog** (English Wikipedia) or a **calf** (Hindi Wikipedia, Times of India) | `d1_ev_20` |
| When the real Panaji trip happened | The days right after the death (Times of India, German Wikipedia, the transcript); **a week later** (English Wikipedia); or that 2-3 October *was* the real trip (EkSukoon) | `d1_ev_11` |
| Why Anju struck Sam | To knock away or break the phone (English and German Wikipedia, The Filmy), or to stop Sam attacking Nandini (Times of India) | `d1_ev_04` |
| Who struck Sam | Every source read says Anju. One IMDb user summary (seen only in a search snippet) says Nandini. | `d1_ev_04` |
| Weekday of 2-3 October | The transcript gives Saturday/Sunday. The sequel's Wikipedia page and promotional bills point to **2014**, when 2 October was a Thursday. | Future timeline work. This is a candidate **potential contradiction**, not a finding. |

## Claims kept out of the data

These come from one source, or are one character's theory rather than an
established fact:

- Meera's step-by-step reconstruction of the alibi, including a solo trip by
  Vijay on 3 October, an ATM withdrawal and a lodge entry. This is *her theory*
  in the transcript, and she says the police lack proof.
- ATM CCTV footage of Vijay on 3 October. Treat it as evidence for later work
  rather than as an event.
- Sam's phone SIM being placed on a truck. This is also Meera's theory.
- Sam's car going into a (quarry) lake. The exact place is single-source.
- *Drishyam 2* dating a witness sighting at the construction site to 3 October 2014.
  This belongs to the sequel's canon and will be added with that film.

## Unknowns

- The exact date and time of Sam's death.
- When and how Vijay moved the body.
- Whether each Panaji witness knowingly lied or honestly misremembered.
- What finally happened to Sam's phone.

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
