"""Evidence engine tests on a small placeholder story (no real movie facts).

Story (film_a), in story order:
    e1: X and Y are at home together.           (truth: "at home")
    e2: X fabricates receipts for a trip.
    e3: Y, who was not told the truth, repeats the trip story; X repeats it too.
"at home" and "away on a trip" are incompatible; "away on a trip" is false.
"""

from engine.evidence import EvidenceAnalysis, Verdict
from engine.models import parse_dataset
from tests.fixtures.placeholder_data import (
    event,
    evidence,
    mental_state,
    proposition,
    statement,
    valid_raw,
)


def story(*, knowledge=None, evidence_items=None, statements=None, extra_props=()):
    raw = valid_raw()
    raw["characters"].append({"id": "char_z", "name": "Character Z", "films": ["film_a"]})
    raw["events"] = [
        event("e1", "film_a", characters=["char_x", "char_y"]),
        event("e2", "film_a", characters=["char_x"], preceded_by=["e1"]),
        event("e3", "film_a", characters=["char_x", "char_y", "char_z"], preceded_by=["e2"]),
        event("b_e1", "film_b"),
    ]
    raw["propositions"] = [
        proposition("p_home", "film_a"),
        proposition("p_trip", "film_a", truth="false", incompatible_with=["p_home"]),
        proposition("p_open", "film_a", truth="unknown"),
        *extra_props,
    ]
    raw["knowledge"] = knowledge if knowledge is not None else [
        mental_state("k_x_home", "film_a", "char_x", "p_home", "e1", how="participated"),
        mental_state("k_y_trip", "film_a", "char_y", "p_trip", "e2", how="inferred"),
    ]
    raw["evidence"] = evidence_items if evidence_items is not None else [
        evidence("receipts", "film_a", created_at="e2", discovered_at="e3", discovered_by=["char_z"],
                 authentic="fabricated", supports=["p_trip"]),
    ]
    raw["statements"] = statements if statements is not None else [
        statement("s_x", "film_a", "char_x", ["char_z"], "e3", "p_trip"),
        statement("s_y", "film_a", "char_y", ["char_z"], "e3", "p_trip"),
    ]
    raw["findings"] = []
    raw["claims"] = []
    return EvidenceAnalysis(parse_dataset(raw))


def verdicts(analysis):
    return {s.id: analysis.verdict(s) for s in analysis.dataset.statements}


def test_speaker_who_believes_incompatible_fact_is_lying():
    assert verdicts(story())["s_x"] is Verdict.LIE


def test_speaker_who_believes_the_falsehood_is_honestly_mistaken():
    assert verdicts(story())["s_y"] is Verdict.HONEST_MISTAKE


def test_incompatibility_recorded_on_either_side_is_used():
    # Here only the TRUE proposition lists the incompatibility; the lie must still be detected.
    analysis = story(
        extra_props=[proposition("p_in", "film_a", incompatible_with=["p_out"]),
                     proposition("p_out", "film_a", truth="false")],
        knowledge=[mental_state("k_x_in", "film_a", "char_x", "p_in", "e1", how="participated")],
        statements=[statement("s_x", "film_a", "char_x", ["char_z"], "e3", "p_out")],
    )
    assert verdicts(analysis)["s_x"] is Verdict.LIE


def test_false_statement_without_recorded_belief():
    analysis = story(knowledge=[])
    assert verdicts(analysis) == {"s_x": Verdict.FALSE_UNEXPLAINED, "s_y": Verdict.FALSE_UNEXPLAINED}


def test_belief_acquired_at_the_same_event_does_not_count():
    analysis = story(knowledge=[mental_state("k_x_home", "film_a", "char_x", "p_home", "e3", how="inferred")])
    assert verdicts(analysis)["s_x"] is Verdict.FALSE_UNEXPLAINED


def test_true_and_unsettled_statements():
    analysis = story(statements=[
        statement("s_true", "film_a", "char_x", ["char_z"], "e3", "p_home"),
        statement("s_open", "film_a", "char_x", ["char_z"], "e3", "p_open"),
    ])
    assert verdicts(analysis) == {"s_true": Verdict.TRUE, "s_open": Verdict.UNSETTLED}


def test_genuine_and_fabricated_evidence_can_both_mislead():
    analysis = story(evidence_items=[
        evidence("fake", "film_a", created_at="e2", authentic="fabricated", supports=["p_trip"]),
        evidence("real", "film_a", created_at="e2", authentic="genuine", supports=["p_trip", "p_home"]),
    ])
    misleading = {item.id: analysis.misleading_for(item) for item in analysis.dataset.evidence}
    assert misleading == {"fake": ["p_trip"], "real": ["p_trip"]}


def test_evidence_with_no_known_time_is_not_judged():
    analysis = story(evidence_items=[evidence("undated", "film_a", supports=["p_trip"])])
    assert analysis.misleading_for(analysis.dataset.evidence[0]) == []


def test_support_report_counts_evidence_and_testimony():
    report = story().support_report()
    assert [(s.kind, s.record_id, s.detail) for s in report["p_trip"]] == [
        ("evidence", "receipts", "fabricated"),
        ("statement", "s_x", "lie"),
        ("statement", "s_y", "honest mistake"),
    ]


def test_e4_discovery_before_creation_is_reported():
    analysis = story(evidence_items=[
        evidence("receipts", "film_a", created_at="e3", discovered_at="e2", discovered_by=["char_x"]),
    ])
    assert [(i.rule, i.record_id) for i in analysis.issues()] == [("E4", "receipts")]


def test_e4_consistent_story_has_no_issues():
    assert story().issues() == []
