"""Run the analysis engines on a dataset and print what they find.

Usage, from the repository root:
    python scripts/run_analysis.py              # analyses data/
    python scripts/run_analysis.py path/to/dir  # analyses another directory

Exit code 1 means the data is invalid. Rule issues are reported but do not fail
the run, because they may be genuine plot holes for review. Add --strict to fail
on issues as well.
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))  # lets this script import `engine` when run directly

from engine.evidence import EvidenceAnalysis  # noqa: E402
from engine.knowledge import KnowledgeAnalysis  # noqa: E402
from engine.models import DatasetError, Truth, load_dataset  # noqa: E402


def main(argv: list[str]) -> int:
    directory = Path(argv[1]) if len(argv) > 1 else REPO_ROOT / "data"
    try:
        dataset = load_dataset(directory)
    except DatasetError as exc:
        print(f"INVALID: {directory}")
        print(exc)
        return 1

    analysis = KnowledgeAnalysis(dataset)
    issues = analysis.issues()
    print(f"Knowledge rules K2/K3: {len(issues)} issue(s)")
    for issue in issues:
        print(f"  {issue}")

    # Derived status of every requirement, at the event that requires it.
    print("\nBeliefs required by events (derived using rule K1):")
    for event in dataset.events:
        for requirement in event.requires_beliefs:
            status = analysis.status(requirement.character, requirement.proposition, event.id)
            print(f"  {event.id}: {requirement.character} -> {requirement.proposition}: {status.value}")

    evidence = EvidenceAnalysis(dataset, analysis)
    evidence_issues = evidence.issues()
    print(f"\nEvidence rule E4: {len(evidence_issues)} issue(s)")
    for issue in evidence_issues:
        print(f"  {issue}")

    print("\nStatements (rules E1, E2):")
    for statement in dataset.statements:
        print(f"  {statement.id}: {statement.speaker} asserts {statement.asserts}: {evidence.verdict(statement).value}")

    print("\nMisleading evidence (rule E3):")
    for item in dataset.evidence:
        for proposition_id in evidence.misleading_for(item):
            print(f"  {item.id} ({item.authentic.value}) supports false {proposition_id}")

    print("\nSupport for false propositions (alibi strength):")
    truth = {p.id: p.truth for p in dataset.propositions}
    for proposition_id, supports in sorted(evidence.support_report().items()):
        if truth[proposition_id] is Truth.FALSE:
            print(f"  {proposition_id}: {len(supports)} supporting item(s)")
            for support in supports:
                print(f"    - {support.kind} {support.record_id}: {support.detail}")
    return 1 if "--strict" in argv and (issues or evidence_issues) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
