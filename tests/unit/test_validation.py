"""Tests use placeholder films/characters/events, not real movie facts."""

import json

import pytest

from engine.models import (
    Acquisition,
    Citation,
    Confidence,
    DatasetError,
    ReviewStatus,
    SourceKind,
    Truth,
    load_dataset,
    parse_dataset,
)
from tests.fixtures.placeholder_data import event as _event
from tests.fixtures.placeholder_data import valid_raw


def test_valid_dataset_produces_typed_records():
    dataset = parse_dataset(valid_raw())
    assert [f.id for f in dataset.films] == ["film_a", "film_b"]
    assert dataset.sources[2].kind is SourceKind.WEB
    first, second, _ = dataset.events
    assert first.location is None
    assert first.sources == (Citation("src_film_a", "0:01:00"), Citation("src_web", None))
    assert first.confidence is Confidence.HIGH
    assert first.review_status is ReviewStatus.REVIEWED
    assert second.preceded_by == ("a_e1",)
    assert second.requires_beliefs[0].proposition == "a_p1"
    assert dataset.propositions[0].truth is Truth.TRUE
    assert dataset.knowledge[0].how is Acquisition.WITNESSED
    assert dataset.knowledge[0].conceals_from == ("char_y",)


def _set_event(index, **changes):
    return lambda d: d["events"][index].update(changes)


def _set_prop(**changes):
    return lambda d: d["propositions"][0].update(changes)


def _set_state(**changes):
    return lambda d: d["knowledge"][0].update(changes)


INVALID_CASES = [
    ("not a list", lambda d: d.update(events={}), "events", "expected a JSON list"),
    ("record not an object", lambda d: d["films"].append("film_c"), "films[2]", "expected a JSON object"),
    ("missing field", lambda d: d["films"][0].pop("title"), "films[0].title", "missing required field"),
    ("wrong type", lambda d: d["films"][0].update(year="2000"), "films[0].year", "expected int"),
    ("bool is not int", lambda d: d["films"][0].update(year=True), "films[0].year", "expected int"),
    ("unknown field (typo)", lambda d: d["films"][0].update(titel="x"), "films[0].titel", "unknown field"),
    ("invalid ID", lambda d: d["films"][0].update(id="Film A"), "films[0].id", "invalid ID"),
    ("empty text", _set_event(0, description="  "), "events[0].description", "must not be empty"),
    ("unknown location omitted", lambda d: d["events"][0].pop("location"), "events[0].location", "use null"),
    ("bad confidence", _set_event(0, confidence="certain"), "events[0].confidence", "must be one of"),
    ("bad review status", _set_event(0, review_status="ok"), "events[0].review_status", "must be one of"),
    ("bad timestamp", lambda d: d["events"][0]["sources"][0].update(timestamp="0:75:00"),
     "events[0].sources[0].timestamp", "invalid timestamp"),
    ("event without sources", _set_event(0, sources=[]), "events[0].sources", "at least one"),
    ("citation not an object", _set_event(0, sources=["src_web"]), "events[0].sources[0]", "expected a JSON object"),
    ("unknown source", lambda d: d["events"][0]["sources"][1].update(source_id="src_zzz"),
     "events[0].sources[1]", "unknown source"),
    ("timestamp on web source", lambda d: d["events"][0]["sources"][1].update(timestamp="0:01:00"),
     "events[0].sources[1].timestamp", "only allowed when citing a film"),
    ("web source without URL", lambda d: d["sources"][2].update(url=None), "sources[2].url", "required for web"),
    ("web source with film", lambda d: d["sources"][2].update(film_id="film_a"),
     "sources[2].film_id", "must be null for web"),
    ("bad URL", lambda d: d["sources"][2].update(url="example.org"), "sources[2].url", "invalid URL"),
    ("film source without film", lambda d: d["sources"][0].update(film_id=None),
     "sources[0].film_id", "required for film"),
    ("film source version with bad URL", lambda d: d["sources"][0].update(url="youtube.com/x"),
     "sources[0].url", "invalid URL"),
    ("film source for unknown film", lambda d: d["sources"][0].update(film_id="film_z"),
     "sources[0].film_id", "unknown film"),
    ("character with no films", lambda d: d["characters"][1].update(films=[]),
     "characters[1].films", "at least one"),
    ("duplicate ID", _set_event(1, id="a_e1"), "events[1].id", "duplicate ID"),
    ("ID reused across types", _set_event(0, id="film_a"), "events[0].id", "duplicate ID"),
    ("character lists unknown film", lambda d: d["characters"][0]["films"].append("film_z"),
     "characters[0].films", "unknown film"),
    ("event in unknown film", lambda d: d["events"].append(_event("z_e1", "film_z") | {"sources": [
        {"source_id": "src_web", "timestamp": None}]}), "events[3].film_id", "unknown film"),
    ("unknown character", _set_event(0, characters=["char_z"]), "events[0].characters", "unknown character"),
    ("character not in that film", _set_event(2, characters=["char_y"]),
     "events[2].characters", "not listed as appearing"),
    ("source from another film", lambda d: d["events"][2]["sources"][0].update(source_id="src_film_a"),
     "events[2].sources[0]", "is the film 'film_a'"),
    ("unknown earlier event", _set_event(0, preceded_by=["a_e9"]), "events[0].preceded_by", "unknown event"),
    ("event precedes itself", _set_event(0, preceded_by=["a_e1"]), "events[0].preceded_by", "cannot precede itself"),
    ("cross-film story order", _set_event(2, preceded_by=["a_e1"]),
     "events[2].preceded_by", "only defined within one film"),
    ("injected story-order cycle", _set_event(0, preceded_by=["a_e2"]),
     "events (film 'film_a')", "impossible story order"),
    # Belief requirements on events
    ("requirement for absent character", _set_event(0, requires_beliefs=[
        {"character": "char_y", "proposition": "a_p1"}]), "events[0].requires_beliefs[0].character", "must be listed"),
    ("requirement on unknown proposition", _set_event(1, requires_beliefs=[
        {"character": "char_x", "proposition": "a_p9"}]),
     "events[1].requires_beliefs[0].proposition", "unknown proposition"),
    ("requirement on another film's proposition", _set_event(2, requires_beliefs=[
        {"character": "char_x", "proposition": "a_p1"}]),
     "events[2].requires_beliefs[0].proposition", "belongs to 'film_a'"),
    # Propositions
    ("false proposition with a start", _set_prop(truth="false"),
     "propositions[0].true_from", "must be null when truth is 'false'"),
    ("proposition starts at unknown event", _set_prop(true_from="a_e9"), "propositions[0].true_from", "unknown event"),
    ("proposition starts in another film", _set_prop(true_from="b_e1"),
     "propositions[0].true_from", "belongs to 'film_b'"),
    ("proposition ends before it starts", _set_prop(true_from="a_e2", true_until="a_e1"),
     "propositions[0].true_until", "does not come after"),
    ("proposition starts and ends at once", _set_prop(true_until="a_e1"),
     "propositions[0].true_until", "does not come after"),
    # Mental states
    ("'knows' cannot be recorded", _set_state(attitude="knows"), "knowledge[0].attitude", "must be one of"),
    ("told without a teller", _set_state(how="told"), "knowledge[0].told_by", "required when how is 'told'"),
    ("teller on a witnessed belief", _set_state(told_by="char_y"), "knowledge[0].told_by", "must be null"),
    ("told by themselves", _set_state(how="told", told_by="char_x"), "knowledge[0].told_by", "by themselves"),
    ("belief about unknown proposition", _set_state(proposition="a_p9"),
     "knowledge[0].proposition", "unknown proposition"),
    ("belief acquired in another film", _set_state(from_event="b_e1"),
     "knowledge[0].from_event", "belongs to 'film_b'"),
    ("concealed from unknown character", _set_state(conceals_from=["char_z"]),
     "knowledge[0].conceals_from", "unknown character"),
    ("belief without sources", _set_state(sources=[]), "knowledge[0].sources", "at least one"),
    # Incompatible propositions
    ("incompatible with itself", _set_prop(incompatible_with=["a_p1"]),
     "propositions[0].incompatible_with", "incompatible with itself"),
    ("incompatible with unknown", _set_prop(incompatible_with=["a_p9"]),
     "propositions[0].incompatible_with", "unknown proposition"),
    # Evidence
    ("bad evidence kind", lambda d: d["evidence"][0].update(kind="rumour"), "evidence[0].kind", "must be one of"),
    ("bad authenticity", lambda d: d["evidence"][0].update(authentic="yes"), "evidence[0].authentic", "must be one of"),
    ("discoverer without discovery", lambda d: d["evidence"][0].update(discovered_at=None),
     "evidence[0].discovered_by", "must be empty"),
    ("evidence created in another film", lambda d: d["evidence"][0].update(created_at="b_e1"),
     "evidence[0].created_at", "belongs to 'film_b'"),
    ("evidence supports unknown proposition", lambda d: d["evidence"][0].update(presented_as_supporting=["a_p9"]),
     "evidence[0].presented_as_supporting", "unknown proposition"),
    ("unknown discoverer", lambda d: d["evidence"][0].update(discovered_by=["char_z"]),
     "evidence[0].discovered_by", "unknown character"),
    # Statements
    ("speaker absent from event", lambda d: d["statements"][0].update(
        at_event="a_e1", speaker="char_y", audience=["char_x"]),
     "statements[0].speaker", "must be listed in event 'a_e1'"),
    ("audience absent from event", lambda d: d["statements"][0].update(at_event="a_e1"),
     "statements[0].audience", "must be listed in event 'a_e1'"),
    ("speaker talks to themselves", lambda d: d["statements"][0].update(audience=["char_x"]),
     "statements[0].audience", "cannot also be the audience"),
    ("statement with no audience", lambda d: d["statements"][0].update(audience=[]),
     "statements[0].audience", "at least one"),
    ("statement asserts unknown proposition", lambda d: d["statements"][0].update(asserts="a_p9"),
     "statements[0].asserts", "unknown proposition"),
    # Curated findings
    ("bad finding ID", lambda d: d["findings"][0].update(id="f_001"), "findings[0].id", "invalid finding ID"),
    ("bad classification", lambda d: d["findings"][0].update(classification="plot hole"),
     "findings[0].classification", "must be one of"),
    ("finding cites unknown event", lambda d: d["findings"][0].update(events=["a_e9"]),
     "findings[0].events", "unknown event"),
    ("finding cites other film's event", lambda d: d["findings"][0].update(events=["b_e1"]),
     "findings[0].events", "belongs to 'film_b'"),
    ("finding with empty alternative", lambda d: d["findings"][0].update(alternative_explanations=[""]),
     "findings[0].alternative_explanations[0]", "non-empty text"),
    ("finding without sources", lambda d: d["findings"][0].update(sources=[]),
     "findings[0].sources", "at least one"),
    # Claimed plot holes
    ("bad claim ID", lambda d: d["claims"][0].update(id="C-1"), "claims[0].id", "invalid claim ID"),
    ("bad claim verdict", lambda d: d["claims"][0].update(verdict="plot hole"),
     "claims[0].verdict", "must be one of"),
    ("bad claim check", lambda d: d["claims"][0].update(check="vibes"), "claims[0].check", "must be one of"),
    ("claim cites unknown record", lambda d: d["claims"][0].update(related_records=["a_zz"]),
     "claims[0].related_records", "unknown record"),
    ("claim cites other film's record", lambda d: d["claims"][0].update(related_records=["b_e1"]),
     "claims[0].related_records", "belongs to 'film_b'"),
]


@pytest.mark.parametrize(
    ("mutate", "path", "fragment"),
    [case[1:] for case in INVALID_CASES],
    ids=[case[0] for case in INVALID_CASES],
)
def test_invalid_dataset_is_rejected(mutate, path, fragment):
    raw = valid_raw()
    mutate(raw)
    with pytest.raises(DatasetError) as info:
        parse_dataset(raw)
    problems = info.value.problems
    assert any(p.path == path and fragment in p.message for p in problems), problems


def test_all_problems_are_reported_together():
    raw = valid_raw()
    raw["films"][0].pop("title")
    raw["events"][0]["confidence"] = "certain"
    with pytest.raises(DatasetError) as info:
        parse_dataset(raw)
    assert {p.path for p in info.value.problems} == {"films[0].title", "events[0].confidence"}


def _write_dataset(directory, raw):
    for name, records in raw.items():
        (directory / f"{name}.json").write_text(json.dumps(records), encoding="utf-8")


def test_load_dataset_reads_directory(tmp_path):
    _write_dataset(tmp_path, valid_raw())
    assert len(load_dataset(tmp_path).events) == 3


def test_load_dataset_reports_missing_file(tmp_path):
    raw = valid_raw()
    del raw["events"]
    _write_dataset(tmp_path, raw)
    with pytest.raises(DatasetError, match="events.json: file not found"):
        load_dataset(tmp_path)


def test_load_dataset_reports_invalid_json(tmp_path):
    _write_dataset(tmp_path, valid_raw())
    (tmp_path / "films.json").write_text("[{", encoding="utf-8")
    with pytest.raises(DatasetError, match="invalid JSON"):
        load_dataset(tmp_path)
