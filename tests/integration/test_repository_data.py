from pathlib import Path

from engine.consistency import build_findings
from engine.evidence import EvidenceAnalysis, Verdict
from engine.knowledge import KnowledgeAnalysis, Status
from engine.models import Classification, load_dataset
from scripts import generate_report
from scripts.generate_report import lean_declarations

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def test_repository_data_is_valid():
    dataset = load_dataset(DATA_DIR)
    assert {film.id for film in dataset.films} == {"drishyam_1", "drishyam_2", "drishyam_3"}


def test_repository_knowledge_issues_are_only_claim_c12():
    issues = KnowledgeAnalysis(load_dataset(DATA_DIR)).issues()
    assert [(i.rule, i.record_id) for i in issues] == [("K2", "d1_ev_32")]


def test_drishyam_1_body_location_beliefs():
    """Vijay knows the body is in the pit when he moves it; Anu and the police act on a false belief."""
    analysis = KnowledgeAnalysis(load_dataset(DATA_DIR))
    assert analysis.status("vijay_salgaonkar", "d1_p_body_in_pit", "d1_ev_13") is Status.KNOWS
    assert analysis.status("anu_salgaonkar", "d1_p_body_in_pit", "d1_ev_19") is Status.FALSE_BELIEF
    assert analysis.status("laxmikant_gaitonde", "d1_p_body_in_pit", "d1_ev_20") is Status.FALSE_BELIEF


def test_drishyam_1_statement_verdicts():
    """The family lies about Panaji; Anu's later reveal is an honest mistake."""
    analysis = EvidenceAnalysis(load_dataset(DATA_DIR))
    verdicts = {s.id: analysis.verdict(s) for s in analysis.dataset.statements}
    for member in ("vijay", "nandini", "anju", "anu"):
        assert verdicts[f"d1_st_alibi_{member}"] is Verdict.LIE
    assert verdicts["d1_st_anu_reveal"] is Verdict.HONEST_MISTAKE
    assert analysis.issues() == []


def test_every_lean_theorem_named_by_a_finding_exists():
    names = {name for finding in build_findings(load_dataset(DATA_DIR)) for name in finding.lean_theorems}
    assert names and names <= lean_declarations()


def test_drishyam_1_potential_contradictions():
    """Only claimed plot hole C-12 (Meera knows Vijay's schooling without being told) is flagged."""
    findings = build_findings(load_dataset(DATA_DIR))
    flagged = [f.id for f in findings if f.classification is Classification.POTENTIAL_CONTRADICTION]
    assert flagged == ["A:k2-d1_ev_32-meera_deshmukh"]


def test_every_claim_points_to_existing_findings():
    data = load_dataset(DATA_DIR)
    finding_ids = {f.id for f in build_findings(data)}
    assert all(f in finding_ids for claim in data.claims for f in claim.related_findings)


def test_published_report_is_up_to_date():
    """The committed report must match the data (regenerate with scripts/generate_report.py)."""
    assert generate_report.main(["generate_report.py", "--check"]) == 0
