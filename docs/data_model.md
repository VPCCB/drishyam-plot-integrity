# Data model

The knowledge base is stored as ten JSON files in [`data/`](../data):
`films.json`, `sources.json`, `characters.json`, `events.json`,
`propositions.json`, `knowledge.json`, `evidence.json`, `statements.json`,
`findings.json` and `claims.json`. Each file holds a JSON list of records.

Run the checker from the repository root:

```powershell
.\.venv\Scripts\python.exe scripts\validate_data.py
```

## General rules

- **IDs** use lowercase letters, digits and single underscores (`drishyam_1`,
  `d1_ev_0001`). They must be unique across *all* files, so an ID always refers
  to exactly one record.
- **Every field is required.** If a value is not known, write `null` where the
  field allows it. Leaving a field out is an error, so "unknown" is always a
  deliberate choice and never an accident.
- **Unknown fields are errors.** This catches typos such as `descripton`.
- **The dataset is all-or-nothing.** If any record has a problem, the whole
  dataset is rejected and every problem is listed. Records are never silently
  dropped.
- Checks run in stages. Reference checks (for example, "does this character
  exist?") run only after every record is well-formed. Story-order checks run
  only after every reference is valid. Fixing the first batch of errors may
  therefore reveal new ones.

## Film

| Field | Type | Meaning |
|---|---|---|
| `id` | ID | For example `drishyam_1` |
| `title` | text | Hindi release title |
| `year` | integer | Release year |

## Source

Every place a fact can come from is listed once in `sources.json`.

| Field | Type | Meaning |
|---|---|---|
| `id` | ID | For example `src_wiki_en_d1` |
| `kind` | `film` / `web` | The film itself, or an online page |
| `title` | text | Human-readable name |
| `url` | URL or `null` | For `web` sources: the page (required). For `film` sources: optionally, the specific version of the film that citation timestamps refer to, since cuts and intros shift timestamps between versions. |
| `film_id` | film ID or `null` | Required for `film` sources; must be `null` for `web` sources (one page may describe several films) |
| `note` | text or `null` | Reliability caveats, for example "based on Wikipedia, not independent" |

## Character

| Field | Type | Meaning |
|---|---|---|
| `id` | ID | Stable across the whole series |
| `name` | text | Display name |
| `films` | list of film IDs | Films the character appears in (at least one) |

## Event

| Field | Type | Meaning |
|---|---|---|
| `id` | ID | Unique event ID |
| `film_id` | film ID | The film whose canon this event belongs to |
| `description` | text | What happens, stated neutrally |
| `characters` | list of character IDs | Characters involved (may be empty) |
| `preceded_by` | list of event IDs | Events that happen **earlier in story time** |
| `location` | text or `null` | `null` means unknown |
| `requires_beliefs` | list of `{character, proposition}` | Beliefs a character must already hold to take part as described (may be empty). The character must be listed in `characters`. Checked by rule K2. |
| `sources` | list of citations | Where this event is supported (at least one) |
| `confidence` | `high` / `medium` / `low` | How certain the record is; see [research notes](research/drishyam_1.md) |
| `review_status` | `draft` / `reviewed` | `reviewed` only after a human checks it against the film |

### Citation

| Field | Type | Meaning |
|---|---|---|
| `source_id` | source ID | A source from `sources.json` |
| `timestamp` | `H:MM:SS` or `null` | **Screen time** at which the event is shown. Allowed only when citing a `film` source. |

## Proposition

A statement that can be true or false **in the story**, i.e. what the
audience is shown. This is kept separate from what any character thinks.

| Field | Type | Meaning |
|---|---|---|
| `id` | ID | For example `d1_p_body_in_pit` |
| `film_id` | film ID | Each film has its own propositions |
| `statement` | text | The statement, written neutrally |
| `truth` | `true` / `false` / `unknown` | `false`: never true in the story. `unknown`: the story does not settle it. |
| `true_from` | event ID or `null` | Only for `truth: true`. The event that makes it true; `null` = from the start. |
| `true_until` | event ID or `null` | Only for `truth: true`. The event that ends it; `null` = never ends. Must come after `true_from`. |
| `incompatible_with` | list of proposition IDs | Propositions that cannot be true at the same time as this one. Record it on either side; the engine treats it as two-way. Used to detect lies (rule E2). |

## Mental state (`knowledge.json`)

A character's attitude towards a proposition, held from an event onwards.

| Field | Type | Meaning |
|---|---|---|
| `id` | ID | For example `d1_kn_05` |
| `film_id` | film ID | |
| `character` | character ID | Whose mental state this is |
| `proposition` | proposition ID | What it is about (same film) |
| `attitude` | `believes` / `suspects` | **"Knows" cannot be recorded.** It is derived (rule K1). |
| `how` | `witnessed` / `participated` / `told` / `inferred` | How it was acquired |
| `told_by` | character ID or `null` | Required when `how` is `told`; otherwise `null` |
| `from_event` | event ID | The event during which it was acquired (same film) |
| `conceals_from` | list of character IDs | Characters it is deliberately hidden from |
| `sources`, `confidence`, `review_status` | | As for events |

### Timing convention

Everything is evaluated at the **start** of an event:

- a proposition made true by event E holds only for events after E;
- a proposition ended by event E still holds at the start of E;
- a belief acquired during event E counts only for events after E.

For example, Vijay *knows* the body is in the pit at the start of the event in
which he moves it.

### Derived status

For a character, a proposition and an event, the engine derives one of:

| Status | Meaning |
|---|---|
| `knows` | Believes it, and it is true at that moment (rule K1) |
| `false belief` | Believes it, but it is false at that moment |
| `belief of unsettled truth` | Believes it, but the recorded story order does not settle whether it is still true |
| `suspects` | Only suspects it |
| `no recorded belief` | Nothing recorded before that event |

Beliefs are never forgotten, so a belief can silently become false when the
world changes. This is exactly how a character ends up acting on outdated
information.

## Evidence (`evidence.json`)

Physical, documentary or recorded evidence. Whether an item is **genuine** is
recorded separately from **what it is used to prove**: a genuine bill can still
support a false alibi.

| Field | Type | Meaning |
|---|---|---|
| `id` | ID | For example `d1_evd_bills` |
| `film_id` | film ID | |
| `kind` | `physical` / `documentary` / `recording` | |
| `description` | text | What the item is |
| `created_at` | event ID or `null` | When it came into existence; `null` = unknown |
| `discovered_at` | event ID or `null` | When investigators found it; `null` = never or unknown |
| `discovered_by` | list of character IDs | Must be empty when `discovered_at` is `null` |
| `authentic` | `genuine` / `fabricated` / `unknown` | Is the item what it appears to be? |
| `presented_as_supporting` | list of proposition IDs | What the item is used to support |
| `sources`, `confidence`, `review_status` | | As for events |

## Statement (`statements.json`)

A character asserting a proposition to others at an event, for example
testimony or a claim under questioning.

| Field | Type | Meaning |
|---|---|---|
| `id` | ID | For example `d1_st_alibi_vijay` |
| `film_id` | film ID | |
| `speaker` | character ID | Must be listed in the event |
| `audience` | list of character IDs | At least one; must be listed in the event; must not include the speaker |
| `at_event` | event ID | When it was said |
| `asserts` | proposition ID | What was claimed |
| `sources`, `confidence`, `review_status` | | As for events |

The engine gives each statement a verdict, judged at the start of its event:
`true`, `lie`, `honest mistake`, `false; speaker's belief not recorded`, or
`truth not settled by the recorded story order`. See rule E2 in
[formal_rules.md](formal_rules.md).

## Finding (`findings.json`)

**Curated** findings, written and reviewed by a human. Automatic findings are
computed by the consistency engine and are not stored. See
`scripts/generate_report.py`.

| Field | Type | Meaning |
|---|---|---|
| `id` | `F-` + three digits | For example `F-001` |
| `film_id` | film ID | |
| `classification` | `verified consistency` / `formal violation` / `potential contradiction` / `unresolved` / `insufficient evidence` | The classes from the project specification |
| `title`, `description` | text | What was found, stated neutrally |
| `events`, `characters` | lists of IDs | What the finding involves (same film) |
| `sources` | list of citations | At least one; screen timestamps strongly preferred |
| `formal_rule` | text | The rule that holds or fails, for example `R5: ...` |
| `lean_theorems` | list of text | Fully qualified Lean names; the report generator fails if any does not exist |
| `confidence`, `review_status` | | As for events |
| `alternative_explanations` | list of text | Other ways to read the finding. A finding is never a "plot hole" by itself. |

## Claimed plot hole (`claims.json`)

Plot holes claimed by critics or viewers, and how the project assesses them.

| Field | Type | Meaning |
|---|---|---|
| `id` | `C-` + two digits | For example `C-12` |
| `film_id` | film ID | |
| `title`, `claim` | text | The claim, paraphrased neutrally |
| `sources` | list of citations | Where the claim was made (usually web sources) |
| `check` | `timeline` / `knowledge` / `evidence` / `calendar` / `plausibility` / `motivation` / `visual continuity` | What kind of check the claim needs |
| `verdict` | `supported` / `refuted` / `unresolved` / `outside formal scope` | `supported`: the engines flag the same problem. `outside formal scope`: a logic model of the story cannot settle it (real-world practice, motivation, filming continuity). |
| `explanation` | text | Why the verdict was reached |
| `related_records` | list of IDs | Events, beliefs, evidence or statements involved (same film) |
| `related_findings` | list of finding IDs | Including automatic ones such as `A:k2-d1_ev_32-meera_deshmukh`; the report generator fails if any does not exist |
| `review_status` | | As for events |

## Story time vs screen time

A citation's `timestamp` records *when the audience sees* an event.
`preceded_by` records *when it happens in the story*. The two can differ, for
example in a flashback. Story order comes only from explicit `preceded_by`
facts; the checker never infers it from timestamps.

## Cross-film rules

- An event's characters must be listed as appearing in that event's film.
- `preceded_by` may only point to events in the **same film**. Each film has
  its own timeline; cross-film links will be modelled separately later.
- An event may cite only its own film as a `film` source. Web sources may be
  cited by events from any film.

## Impossible story order

If the `preceded_by` facts within a film form a cycle (A before B, B before A),
the dataset is rejected. The Lean theorem `cycle_means_inconsistent` in
[`lean/Drishyam/Timeline.lean`](../lean/Drishyam/Timeline.lean) proves that no
consistent timeline can exist in that case.
