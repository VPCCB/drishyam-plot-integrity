"""Run the analysis engines on a dataset and print what they find.

Usage, from the repository root:
    python scripts/run_analysis.py              # analyses data/
    python scripts/run_analysis.py path/to/dir  # analyses another directory

Exit code 0 means no issues; 1 means the data is invalid or issues were found.
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))  # lets this script import `engine` when run directly

from engine.knowledge import KnowledgeAnalysis  # noqa: E402
from engine.models import DatasetError, load_dataset  # noqa: E402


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
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
