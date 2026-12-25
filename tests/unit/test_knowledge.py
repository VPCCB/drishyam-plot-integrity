"""Knowledge engine tests on a small placeholder story (no real movie facts).

Story (film_a), in story order:
    e1: X and Y hide an object in a box.        -> "object in box" becomes true
    e2: X tells Z (who was not there) about it.
    e3: Y secretly moves the object elsewhere.  -> "object in box" stops being true
    e4: Z opens the box, relying on the belief.
By default e4 is only known to come after e2; `e4_after=("e3",)` fixes it after e3.
"""

import pytest

from engine.knowledge import KnowledgeAnalysis, Status
from engine.models import Truth, parse_dataset
from tests.fixtures.placeholder_data import event, mental_state, proposition, valid_raw

DEFAULT_KNOWLEDGE = [
    mental_state("k_x", "film_a", "char_x", "p_box", "e1", how="participated"),
    mental_state("k_y", "film_a", "char_y", "p_box", "e1", how="participated"),
    mental_state("k_z", "film_a", "char_z", "p_box", "e2", how="told", told_by="char_x"),
]


def story(*, knowledge=DEFAULT_KNOWLEDGE, e4_after=("e2",), e4_requires=(("char_z", "p_box"),)):
    raw = valid_raw()
    raw["characters"].append({"id": "char_z", "name": "Character Z", "films": ["film_a"]})
    raw["events"] = [
        event("e1", "film_a", characters=["char_x", "char_y"]),
        event("e2", "film_a", characters=["char_x", "char_z"], preceded_by=["e1"]),
        event("e3", "film_a", characters=["char_y"], preceded_by=["e2"]),
        event("e4", "film_a", characters=["char_z"], preceded_by=list(e4_after), requires=e4_requires),
        event("b_e1", "film_b"),
    ]
    raw["propositions"] = [
        proposition("p_box", "film_a", true_from="e1", true_until="e3"),
        proposition("p_never", "film_a", truth="false"),
    ]
    raw["knowledge"] = list(knowledge)
    raw["evidence"] = []
    raw["statements"] = []
    raw["findings"] = []
    raw["claims"] = []
    return KnowledgeAnalysis(parse_dataset(raw))


def issue_ids(analysis):
    return [(issue.rule, issue.record_id) for issue in analysis.issues()]


def test_consistent_story_has_no_issues():
    assert story().issues() == []


@pytest.mark.parametrize(("event_id", "truth"), [
    ("e1", Truth.FALSE),    # made true *by* e1, so not yet true at its start
    ("e2", Truth.TRUE),
    ("e3", Truth.TRUE),     # ended *by* e3, so still true at its start
    ("e4", Truth.UNKNOWN),  # e4 is after e2, but its order relative to e3 is not recorded
])
def test_truth_is_evaluated_at_the_start_of_each_event(event_id, truth):
    assert story().truth_at("p_box", event_id) is truth


def test_belief_is_knowledge_while_true():
    assert story().status("char_y", "p_box", "e3") is Status.KNOWS


def test_belief_becomes_false_once_the_fact_changes():
    assert story(e4_after=("e3",)).status("char_z", "p_box", "e4") is Status.FALSE_BELIEF


def test_unsettled_when_story_order_is_missing():
    assert story().status("char_z", "p_box", "e4") is Status.UNSETTLED_BELIEF


def test_belief_is_not_held_during_the_event_that_creates_it():
    analysis = story()
    assert analysis.status("char_x", "p_box", "e1") is Status.NO_STATE
    assert analysis.status("char_x", "p_box", "e2") is Status.KNOWS


def test_suspicion_is_not_knowledge():
    analysis = story(knowledge=[
        mental_state("k_x", "film_a", "char_x", "p_box", "e1", attitude="suspects", how="inferred"),
    ], e4_requires=())
    assert analysis.status("char_x", "p_box", "e2") is Status.SUSPECTS


def test_belief_in_something_never_true_is_false():
    analysis = story(knowledge=[
        mental_state("k_x", "film_a", "char_x", "p_never", "e1", how="inferred"),
    ], e4_requires=())
    assert analysis.status("char_x", "p_never", "e2") is Status.FALSE_BELIEF


def test_k2_acting_before_learning_is_reported():
    analysis = story(knowledge=[
        DEFAULT_KNOWLEDGE[0],
        mental_state("k_z", "film_a", "char_z", "p_box", "e4", how="told", told_by="char_x"),
    ])
    assert issue_ids(analysis) == [("K2", "e4")]


def test_k2_missing_belief_is_reported():
    assert issue_ids(story(knowledge=[])) == [("K2", "e4")]


def test_k3_witness_must_be_present():
    analysis = story(knowledge=[
        DEFAULT_KNOWLEDGE[0],
        mental_state("k_z", "film_a", "char_z", "p_box", "e1", how="witnessed"),
    ])
    assert issue_ids(analysis) == [("K3", "k_z")]


def test_k3_teller_must_hold_belief_strictly_earlier():
    analysis = story(knowledge=[
        mental_state("k_x", "film_a", "char_x", "p_box", "e2", how="inferred"),
        mental_state("k_z", "film_a", "char_z", "p_box", "e2", how="told", told_by="char_x"),
    ])
    assert issue_ids(analysis) == [("K3", "k_z")]


def test_k3_teller_without_any_belief():
    analysis = story(knowledge=[DEFAULT_KNOWLEDGE[2]])
    assert issue_ids(analysis) == [("K3", "k_z")]


def test_inferred_belief_needs_no_teller_or_presence():
    analysis = story(knowledge=[
        mental_state("k_z", "film_a", "char_z", "p_box", "e2", how="inferred"),
    ])
    assert analysis.issues() == []


def test_truth_across_films_is_refused():
    with pytest.raises(ValueError, match="different films"):
        story().truth_at("p_box", "b_e1")
