# Drishyam Plot Integrity Engine

An open-source research project asking:

> **How far can formal verification take us in analysing the logical consistency
> of complex fictional narratives, and how can AI help construct the formal
> representation?**

The case study is the **Hindi** *Drishyam* (2015). The Malayalam originals are
deliberately out of scope. The Hindi sequels, *Drishyam 2* (2022) and *Drishyam:
The Conclusion* (2026), are **deferred**: they remain in the film registry as
placeholders but have no data, and may be added later.

> ⚠️ **Status: Phase 2 (first film).** All Drishyam (2015) events are reviewed
> against the film. The project has one finding (F-001, below), checked against the film by a
> single reviewer.
>
> 📄 **Read the [consistency report](reports/drishyam_1_consistency.md)**: one formal violation, one
> supported claimed plot hole, three refuted ones, and what each character knows, believes or lies about.

## Why Lean?

Python handles data, validation and orchestration. [Lean 4](https://lean-lang.org/)
is a proof assistant: a computer program checks every logical step of a proof. We use it
to *prove* the rules the Python engine relies on: story order cannot loop, knowledge
must have an origin, lies told by people who know the truth are false, and stated
weekdays must match the calendar. See [docs/formal_rules.md](docs/formal_rules.md).

## Repository layout

```
data/              The knowledge base (JSON); see docs/data_model.md
docs/              Design documentation
engine/models/     Python: typed records and dataset validation
engine/consistency/ Python: findings and the consistency report (Module E)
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

This prints any rule issues; what each character knows, falsely believes or only suspects when an event depends on it; whether each statement is true, a lie or an honest mistake; which evidence is misleading; and how much support each false claim has. Rule issues are reported but do not make the command fail, because they may be genuine plot holes to review. Add `--strict` to make it fail on issues.

Generate the consistency report:

```powershell
.\.venv\Scripts\python.exe scripts\generate_report.py
```

This writes `reports/drishyam_1_consistency.md`, which is published in the repository. After changing anything in `data/`, regenerate it; GitHub's automatic checks run `generate_report.py --check` and fail if the committed report is out of date. The report opens with a plain-English summary, then lists every finding with its classification, formal rule, Lean theorems, events, characters, sources, confidence, alternative explanations and review status. It also assesses **plot holes claimed by critics and viewers** (`data/claims.json`) as supported, refuted, unresolved or outside formal scope, followed by the derived analysis. It fails if a finding names a Lean theorem that does not exist, a claim points to a finding that does not exist, or the Lean file generated from the data is out of date.

Check the Lean proofs. After changing anything in `data/`, first regenerate the Lean file that encodes the data:

```powershell
.\.venv\Scripts\python.exe scripts\generate_lean.py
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
| `Data.Drishyam1.no_event_before_itself` | **On the real data:** the reviewed Drishyam (2015) story order contains no loops. |
| `Data.Drishyam1.all_explained` | **On the real data:** every "told" belief was told by someone who knew earlier, in every timeline consistent with the data. |
| `Data.Drishyam1.k2_*` | **On the real data:** every belief an event depends on was acquired before that event. |
| `drishyam_1_weekday_claim_inconsistent` | **Finding F-001 (formal violation).** In the film, Anju says the day after 2 October was a Sunday (1:24:00), and a TV broadcast is dated 6 December 2014 (2:20:55). But 3 October 2014 was a Friday. A companion theorem shows the claim also fails for 2013. Reviewed by one person; see [research notes](docs/research/drishyam_1.md). |

See [docs/formal_rules.md](docs/formal_rules.md) for each rule's definitions, assumptions and trust level.

## Limitations

- Drishyam (2015) has 30 events, 15 character mental states, 5 pieces of evidence and 7 statements, all reviewed against the film by one reviewer (most without screen timestamps yet); see [docs/research/drishyam_1.md](docs/research/drishyam_1.md). The other films have no data yet.
- Story time is modelled as natural numbers; only relative order matters.
- Python and Lean are connected for story order and character knowledge: Lean re-checks the real data. Evidence verdicts and the weekday finding are not yet generated from the data.

## Roadmap

1. **Foundation** (done): environments, timeline ordering, first theorems.
2. **First film** (done): Drishyam (2015) events, characters, knowledge, evidence and statements, all reviewed.
3. **AI extraction**: structured LLM extraction with human review.
4. **Formal verification** (in progress): knowledge, evidence and causal rules, plus Lean generated from approved data.
5. **Series expansion** (deferred): Drishyam 2 and Drishyam: The Conclusion.
6. **Application**: an interactive explorer for Drishyam (2015).

## License

[MIT](LICENSE)
