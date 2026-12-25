"""Check that a dataset directory is valid.

Usage, from the repository root:
    python scripts/validate_data.py              # checks data/
    python scripts/validate_data.py path/to/dir  # checks another directory
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))  # lets this script import `engine` when run directly

from engine.models import DatasetError, load_dataset  # noqa: E402


def main(argv: list[str]) -> int:
    directory = Path(argv[1]) if len(argv) > 1 else REPO_ROOT / "data"
    try:
        dataset = load_dataset(directory)
    except DatasetError as exc:
        print(f"INVALID: {directory}")
        print(exc)
        return 1
    print(
        f"OK: {directory} ({len(dataset.films)} films, {len(dataset.sources)} sources, "
        f"{len(dataset.characters)} characters, {len(dataset.events)} events, "
        f"{len(dataset.propositions)} propositions, {len(dataset.knowledge)} mental states, "
        f"{len(dataset.evidence)} evidence, {len(dataset.statements)} statements)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
