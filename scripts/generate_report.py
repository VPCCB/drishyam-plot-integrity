"""Write the plot consistency report for Drishyam (2015).

Usage, from the repository root:
    python scripts/generate_report.py          # (re)writes the report
    python scripts/generate_report.py --check  # fails if the committed report is out of date (used in CI)

Writes reports/drishyam_1_consistency.md. Exit code 1 means the data is invalid,
a finding names a Lean theorem that does not exist, or the generated Lean file
is out of date.
"""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))  # lets this script import `engine` and `scripts` when run directly

from engine.consistency import build_findings, render_report  # noqa: E402
from engine.models import DatasetError, load_dataset  # noqa: E402
from scripts.generate_lean import OUTPUT as GENERATED_LEAN_FILE  # noqa: E402
from scripts.generate_lean import generate  # noqa: E402

FILM_ID = "drishyam_1"
REPORT = REPO_ROOT / "reports" / "drishyam_1_consistency.md"
DECLARATION = re.compile(r"^\s*(?:theorem|def)\s+(\S+)", re.MULTILINE)
NAMESPACE = re.compile(r"^namespace\s+(\S+)", re.MULTILINE)


def lean_declarations() -> set[str]:
    """Fully qualified names of theorems and definitions in the Lean sources."""
    names: set[str] = set()
    for path in (REPO_ROOT / "lean" / "Drishyam").rglob("*.lean"):
        text = path.read_text(encoding="utf-8")
        namespace = NAMESPACE.search(text)
        prefix = f"{namespace.group(1)}." if namespace else ""
        names.update(prefix + name for name in DECLARATION.findall(text))
    return names


def main(argv: list[str]) -> int:
    check_only = "--check" in argv
    try:
        dataset = load_dataset(REPO_ROOT / "data")
    except DatasetError as exc:
        print(f"INVALID data\n{exc}")
        return 1
    findings = build_findings(dataset)
    declared = lean_declarations()
    names = {name for finding in findings for name in finding.lean_theorems}
    lean_status = {name: name in declared for name in names}
    lean_current = GENERATED_LEAN_FILE.read_text(encoding="utf-8") == generate(dataset)

    content = render_report(dataset, findings, FILM_ID, lean_status=lean_status, lean_file_current=lean_current)
    if check_only:
        current = REPORT.read_text(encoding="utf-8") if REPORT.exists() else ""
        if current != content:
            print(f"OUT OF DATE: {REPORT.relative_to(REPO_ROOT)}. Run: python scripts/generate_report.py")
            return 1
        print(f"OK: {REPORT.relative_to(REPO_ROOT)} is up to date")
    else:
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(content, encoding="utf-8", newline="\n")
        print(f"Wrote {REPORT.relative_to(REPO_ROOT)} ({len(findings)} findings)")

    missing = sorted(name for name, ok in lean_status.items() if not ok)
    for name in missing:
        print(f"MISSING Lean theorem: {name}")
    finding_ids = {f.id for f in findings}
    dangling = [(c.id, f) for c in dataset.claims for f in c.related_findings if f not in finding_ids]
    for claim_id, finding_id in dangling:
        print(f"MISSING finding {finding_id} referenced by claim {claim_id}")
    if not lean_current:
        print("OUT OF DATE: generated Lean file. Run: python scripts/generate_lean.py")
    return 1 if missing or dangling or not lean_current else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
