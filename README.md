# Drishyam Plot Integrity Engine

An open-source research project asking:

> **How far can formal verification take us in analysing the logical consistency
> of complex fictional narratives, and how can AI help construct the formal
> representation?**

The case study is the **Hindi** *Drishyam* film series (2015, 2022, 2026). The Malayalam
originals are deliberately out of scope.

> ⚠️ **Status: Phase 1 (foundation).** No movie data has been encoded yet, and the
> project has published no findings about the films.

## Why Lean?

Python handles data, validation and orchestration. [Lean 4](https://lean-lang.org/)
is a proof assistant: a computer program checks every logical step of a proof. We use it
to *prove* the rules the Python engine relies on. Today that means one rule: a timeline
whose facts imply an event happens before itself cannot be consistent.

## Repository layout

```
engine/timeline/   Python: story-time "happens before" reasoning
lean/Drishyam/     Lean 4: formal definitions and theorems
tests/unit/        pytest tests (positive, negative, injected contradictions)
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

## Limitations

- No film data yet; the tests use abstract events (`e1`, `e2`, ...).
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
