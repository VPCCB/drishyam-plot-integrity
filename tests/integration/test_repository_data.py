from pathlib import Path

from engine.consistency import build_findings
from engine.evidence import EvidenceAnalysis, Verdict
from engine.knowledge import KnowledgeAnalysis, Status
from engine.models import Classification, load_dataset
from scripts.generate_report import lean_declarations

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def test_repository_data_is_valid():
    dataset = load_dataset(DATA_DIR)
    assert {film.id for film in dataset.films} == {"drishyam_1", "drishyam_2", "drishyam_3"}


def test_repository_data_has_no_knowledge_issues():
    assert KnowledgeAnalysis(load_dataset(DATA_DIR)).issues() == []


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


def test_drishyam_1_has_no_potential_contradictions():
    findings = build_findings(load_dataset(DATA_DIR))
    assert not [f.id for f in findings if f.classification is Classification.POTENTIAL_CONTRADICTION]
