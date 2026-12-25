# Drishyam Plot Integrity Engine

An open-source research project asking:

> **How far can formal verification take us in analysing the logical consistency
> of complex fictional narratives, and how can AI help construct the formal
> representation?**

The case study is the **Hindi** *Drishyam* film series (2015, 2022, 2026). The Malayalam
originals are deliberately out of scope.

> ⚠️ **Status: Phase 2 (first film).** All Drishyam (2015) events are reviewed
> against the film. The project has one finding (F-001, below), checked against the film by a
> single reviewer.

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
engine/evidence/   Python: evidence and testimony rules (E1-E4)
engine/knowledge/  Python: character knowledge rules (K1-K3)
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

Run the analysis (character knowledge and evidence rules):

```powershell
.\.venv\Scripts\python.exe scripts\run_analysis.py
```

This prints any rule issues (expected: `0 issue(s)`); what each character knows, falsely believes or only suspects when an event depends on it; whether each statement is true, a lie or an honest mistake; which evidence is misleading; and how much support each false claim has.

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
| `origin_exists` | If every "told" belief was told by someone who held it earlier (rule K3), every belief traces back to a first-hand origin: no knowledge comes from nowhere. |
| `false_belief_not_knowledge` | A false belief is never knowledge (rule K1). |
| `knower_lie_is_false` | A lie told by someone who knows the incompatible truth always asserts something false (rule E2). |
| `no_knowing_incompatible` | Nobody can know two incompatible propositions. |
| `drishyam_1_weekday_claim_inconsistent` | **Finding F-001 (formal violation).** In the film, Anju says the day after 2 October was a Sunday (1:24:00), and a TV broadcast is dated 6 December 2014 (2:20:55). But 3 October 2014 was a Friday. A companion theorem shows the claim also fails for 2013. Reviewed by one person; see [research notes](docs/research/drishyam_1.md). |

See [docs/formal_rules.md](docs/formal_rules.md) for each rule's definitions, assumptions and trust level.

## Limitations

- Drishyam (2015) has 28 events and 11 character mental states, all reviewed against the film by one reviewer (most without screen timestamps yet). Evidence, statements and 4 further mental states are drafts; see [docs/research/drishyam_1.md](docs/research/drishyam_1.md). The other films have no data yet.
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
