# Drishyam Plot Integrity Engine

An open-source research project asking:

> **How far can formal verification take us in analysing the logical consistency
> of complex fictional narratives, and how can AI help construct the formal
> representation?**

The case study is the **Hindi** *Drishyam* film series (2015, 2022, 2026). The Malayalam
originals are deliberately out of scope.

> ⚠️ **Status: Phase 2 (first film).** The data for Drishyam (2015) is partly
> reviewed, and the project has published no findings about the films.

## Why Lean?

Python handles data, validation and orchestration. [Lean 4](https://lean-lang.org/)
is a proof assistant: a computer program checks every logical step of a proof. We use it
to *prove* the rules the Python engine relies on. Today that means one rule: a timeline
whose facts imply an event happens before itself cannot be consistent.

## Repository layout

```
data/              The knowledge base (JSON); see docs/data_model.md
docs/              Design documentation
engine/models/     Python: typed records and dataset validation
engine/timeline/   Python: story-time "happens before" reasoning
lean/Drishyam/     Lean 4: formal definitions and theorems
scripts/           Command-line tools
tests/             pytest tests (unit and integration)
reports/           Generated analysis output (not committed)
```

## Installation (Windows / PowerShell)

Requirements: Python 3.12+, Git, and Lean 4 via
[elan](https://github.com/leanprover/elan).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Usage

Run the Python tests:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Check the data files:

```powershell
.\.venv\Scripts\python.exe scripts\validate_data.py
```

This prints `OK: ...` with record counts. If anything is wrong, it prints `INVALID` and lists every problem.

Check the Lean proofs:

```powershell
cd lean
lake build
```

`lake build` must end with `Build completed successfully`.

## Current verified results

| Lean theorem | Meaning |
|---|---|
| `before_sound` | Any story-time assignment that respects the facts also respects every ordering derived from them. |
| `cycle_means_inconsistent` | If the facts imply an event happens before itself, no consistent story time exists. |
| `weekday_unique` | A calendar date matches at most one weekday. |
| `drishyam_1_weekday_claim_inconsistent` | *Under reviewer-confirmed assumptions* (Anju says the day after 2 October was a Sunday; the story year is 2014), the claim does not match the calendar: 3 October 2014 was a Friday. This is a candidate finding and is not yet published. |

See [docs/formal_rules.md](docs/formal_rules.md) for each rule's definitions, assumptions and trust level.

## Limitations

- Drishyam (2015) has 27 events, of which 9 have been reviewed against the film. The rest are drafts from online research; see [docs/research/drishyam_1.md](docs/research/drishyam_1.md). The other films have no data yet.
- Story time is modelled as natural numbers; only relative order matters.
- Python and Lean are not yet connected: Lean proves the rule, Python applies it.

## Roadmap

1. **Foundation** (in progress): environments, timeline ordering, first theorems.
2. **First film**: Drishyam (2015): character registry and manually reviewed scenes.
3. **AI extraction**: structured LLM extraction with human review.
4. **Formal verification**: knowledge, evidence and causal rules, plus Lean generated from approved data.
5. **Series expansion**: Drishyam 2 and Drishyam: The Conclusion.
6. **Application**: an interactive explorer.

## License

[MIT](LICENSE)
