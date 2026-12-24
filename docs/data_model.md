# Data model

The knowledge base is stored as four JSON files in [`data/`](../data):
`films.json`, `sources.json`, `characters.json` and `events.json`. Each file
holds a JSON list of records.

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
| `sources` | list of citations | Where this event is supported (at least one) |
| `confidence` | `high` / `medium` / `low` | How certain the record is; see [research notes](research/drishyam_1.md) |
| `review_status` | `draft` / `reviewed` | `reviewed` only after a human checks it against the film |

### Citation

| Field | Type | Meaning |
|---|---|---|
| `source_id` | source ID | A source from `sources.json` |
| `timestamp` | `H:MM:SS` or `null` | **Screen time** at which the event is shown. Allowed only when citing a `film` source. |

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
