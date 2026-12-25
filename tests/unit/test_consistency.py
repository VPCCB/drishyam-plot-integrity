"""Consistency engine tests on placeholder data (no real movie facts)."""

from engine.consistency import build_findings, render_report
from engine.models import Classification, parse_dataset
from tests.fixtures.placeholder_data import event, evidence, mental_state, proposition, statement, valid_raw


def dataset(**overrides):
    raw = valid_raw()
    raw["characters"].append({"id": "char_z", "name": "Character Z", "films": ["film_a"]})
    raw["events"] = [
        event("e1", "film_a", characters=["char_x", "char_y"]),
        event("e2", "film_a", characters=["char_x", "char_z"], preceded_by=["e1"]),
        event("e3", "film_a", characters=["char_z", "char_y"], preceded_by=["e2"], requires=[("char_z", "p_home")]),
        event("b_e1", "film_b"),
    ]
    raw["propositions"] = [proposition("p_home", "film_a"),
                           proposition("p_trip", "film_a", truth="false", incompatible_with=["p_home"])]
    raw["knowledge"] = [mental_state("k_x", "film_a", "char_x", "p_home", "e1", how="participated"),
                        mental_state("k_z", "film_a", "char_z", "p_home", "e2", how="told", told_by="char_x")]
    raw["evidence"] = [evidence("receipts", "film_a", created_at="e1", discovered_at="e3", discovered_by=["char_z"],
                                supports=["p_trip"])]
    raw["statements"] = [statement("s_y", "film_a", "char_y", ["char_z"], "e3", "p_trip")]
    raw["findings"] = []
    raw["claims"] = []
    raw.update(overrides)
    return parse_dataset(raw)


def by_id(findings):
    return {f.id: f for f in findings}


def test_consistent_placeholder_story_is_verified():
    findings = by_id(build_findings(dataset()))
    for finding_id in ("A:story-order", "A:belief-origins", "A:k2-e3-char_z", "A:evidence-timing"):
        assert findings[finding_id].classification is Classification.VERIFIED_CONSISTENCY


def test_k2_violation_becomes_potential_contradiction():
    findings = by_id(build_findings(dataset(knowledge=[])))
    assert findings["A:k2-e3-char_z"].classification is Classification.POTENTIAL_CONTRADICTION


def test_k3_violation_becomes_potential_contradiction():
    told_without_teller = [mental_state("k_z", "film_a", "char_z", "p_home", "e2", how="told", told_by="char_x")]
    findings = by_id(build_findings(dataset(knowledge=told_without_teller)))
    assert findings["A:k3-k_z"].classification is Classification.POTENTIAL_CONTRADICTION
    assert "A:belief-origins" not in findings


def test_e4_violation_becomes_potential_contradiction():
    early = [evidence("receipts", "film_a", created_at="e3", discovered_at="e2", discovered_by=["char_z"])]
    findings = by_id(build_findings(dataset(evidence=early)))
    assert findings["A:e4-receipts"].classification is Classification.POTENTIAL_CONTRADICTION


def test_undecidable_statement_is_insufficient_evidence():
    finding = by_id(build_findings(dataset()))["A:sincerity-s_y"]
    assert finding.classification is Classification.INSUFFICIENT_EVIDENCE
    assert finding.alternative_explanations  # never classified without alternatives


def test_unknown_origin_and_authenticity_are_unresolved():
    item = [evidence("relic", "film_a", discovered_at="e3", discovered_by=["char_z"], authentic="unknown",
                     supports=["p_trip"])]
    findings = by_id(build_findings(dataset(evidence=item)))
    assert findings["A:origin-relic"].classification is Classification.UNRESOLVED
    assert findings["A:authenticity-relic"].classification is Classification.UNRESOLVED


def test_finding_traces_back_to_its_records():
    finding = by_id(build_findings(dataset()))["A:k2-e3-char_z"]
    assert finding.events == ("e2", "e3")
    assert {"char_x", "char_z"} <= set(finding.characters)
    assert finding.sources


def test_automatic_finding_is_draft_if_any_input_is_draft():
    # The placeholder mental states are drafts; the events are reviewed.
    assert by_id(build_findings(dataset()))["A:k2-e3-char_z"].review_status.value == "draft"


def test_curated_findings_come_first_by_classification():
    raw_finding = valid_raw()["findings"][0] | {"events": ["e1"], "characters": ["char_x"]}
    findings = build_findings(dataset(findings=[raw_finding]))
    assert findings[0].id == "F-001"


def test_report_flags_missing_lean_theorems():
    data = dataset()
    report = render_report(data, build_findings(data), "film_a", lean_status={}, lean_file_current=False)
    assert "out of date" in report
    assert "# Consistency report: Film A (2000)" in report


def test_report_uses_names_not_ids():
    data = dataset()
    report = render_report(data, build_findings(data), "film_a", lean_status={}, lean_file_current=True)
    summary = report.split("## Summary")[0]
    assert "## In plain English" in summary
    assert "Character Y" in summary and "char_y" not in summary
    assert '"Placeholder proposition p_trip"' in report
