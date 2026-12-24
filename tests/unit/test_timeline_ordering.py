"""Tests use abstract event IDs (e1, e2, ...), not real movie facts."""

import pytest

from engine.timeline import ImpossibleOrderingError, Timeline


def test_direct_fact_is_respected():
    timeline = Timeline([("e1", "e2")])
    assert timeline.happens_before("e1", "e2")
    assert not timeline.happens_before("e2", "e1")


def test_transitivity_derives_new_ordering():
    timeline = Timeline([("e1", "e2"), ("e2", "e3")])
    assert timeline.happens_before("e1", "e3")


def test_unrelated_events_have_unknown_order():
    timeline = Timeline([("e1", "e2"), ("e3", "e4")])
    assert not timeline.happens_before("e1", "e3")
    assert not timeline.happens_before("e3", "e1")


def test_event_is_not_before_itself():
    timeline = Timeline([("e1", "e2")])
    assert not timeline.happens_before("e1", "e1")


def test_self_ordering_is_rejected():
    with pytest.raises(ImpossibleOrderingError):
        Timeline([("e1", "e1")])


def test_injected_two_event_contradiction_is_rejected():
    with pytest.raises(ImpossibleOrderingError):
        Timeline([("e1", "e2"), ("e2", "e1")])


def test_injected_long_cycle_is_rejected():
    with pytest.raises(ImpossibleOrderingError):
        Timeline([("e1", "e2"), ("e2", "e3"), ("e3", "e4"), ("e4", "e1")])


def test_unknown_event_raises():
    timeline = Timeline([("e1", "e2")])
    with pytest.raises(KeyError):
        timeline.happens_before("e1", "missing")


def test_empty_timeline_is_valid():
    assert Timeline([]).events == frozenset()


def test_registered_event_without_facts_is_known():
    timeline = Timeline([("e1", "e2")], events=["e3"])
    assert not timeline.happens_before("e1", "e3")
