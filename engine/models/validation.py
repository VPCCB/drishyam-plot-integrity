"""Load and check dataset JSON files.

Every problem is collected and reported together, so one run shows all
mistakes. A dataset with any problem is rejected as a whole: records are never
silently dropped.
"""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, TypeVar

from engine.models.records import (
    Acquisition,
    Attitude,
    Authenticity,
    BeliefRequirement,
    Character,
    Citation,
    Claim,
    ClaimCheck,
    ClaimVerdict,
    Classification,
    Confidence,
    Dataset,
    Event,
    Evidence,
    EvidenceKind,
    Film,
    Finding,
    MentalState,
    Proposition,
    ReviewStatus,
    Source,
    SourceKind,
    Statement,
    Truth,
)
from engine.timeline import ImpossibleOrderingError, Timeline

ID_PATTERN = re.compile(r"^[a-z0-9]+(_[a-z0-9]+)*$")
TIMESTAMP_PATTERN = re.compile(r"^\d{1,2}:[0-5]\d:[0-5]\d$")
COLLECTIONS = (
    "films", "sources", "characters", "events", "propositions", "knowledge", "evidence", "statements", "findings",
    "claims",
)
FINDING_ID_PATTERN = re.compile(r"^F-\d{3}$")
CLAIM_ID_PATTERN = re.compile(r"^C-\d{2}$")

R = TypeVar("R")
E = TypeVar("E", bound=Enum)


@dataclass(frozen=True)
class Problem:
    path: str  # where the problem is, e.g. "events[2].film_id"
    message: str

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


class DatasetError(ValueError):
    def __init__(self, problems: list[Problem]) -> None:
        self.problems = problems
        lines = "\n".join(f"  {p}" for p in problems)
        super().__init__(f"{len(problems)} problem(s):\n{lines}")


def load_dataset(directory: str | Path) -> Dataset:
    """Read one JSON file per collection (films.json, sources.json, ...) from `directory`."""
    directory = Path(directory)
    raw: dict[str, Any] = {}
    problems: list[Problem] = []
    for name in COLLECTIONS:
        path = directory / f"{name}.json"
        try:
            raw[name] = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            problems.append(Problem(str(path), "file not found"))
        except json.JSONDecodeError as exc:
            problems.append(Problem(str(path), f"invalid JSON: {exc}"))
    if problems:
        raise DatasetError(problems)
    return parse_dataset(raw)


def parse_dataset(raw: dict[str, Any]) -> Dataset:
    """Check raw JSON data and convert it into typed records."""
    problems: list[Problem] = []
    dataset = Dataset(
        films=tuple(_parse_collection(raw, "films", _parse_film, problems)),
        sources=tuple(_parse_collection(raw, "sources", _parse_source, problems)),
        characters=tuple(_parse_collection(raw, "characters", _parse_character, problems)),
        events=tuple(_parse_collection(raw, "events", _parse_event, problems)),
        propositions=tuple(_parse_collection(raw, "propositions", _parse_proposition, problems)),
        knowledge=tuple(_parse_collection(raw, "knowledge", _parse_mental_state, problems)),
        evidence=tuple(_parse_collection(raw, "evidence", _parse_evidence, problems)),
        statements=tuple(_parse_collection(raw, "statements", _parse_statement, problems)),
        findings=tuple(_parse_collection(raw, "findings", _parse_finding, problems)),
        claims=tuple(_parse_collection(raw, "claims", _parse_claim, problems)),
    )

    # Later checks assume each record is individually well-formed.
    if not problems:
        _check_references(dataset, problems)
    if not problems:
        _check_story_order(dataset, problems)

    if problems:
        raise DatasetError(problems)
    return dataset


class _Fields:
    """Reads fields from one JSON object, recording a Problem for each bad one."""

    def __init__(self, data: dict[str, Any], path: str, problems: list[Problem]) -> None:
        self.data = data
        self.path = path
        self.problems = problems
        self._used: set[str] = set()

    def fail(self, key: str, message: str) -> None:
        self.problems.append(Problem(f"{self.path}.{key}", message))

    def is_null(self, key: str) -> bool:
        """True only if the field is present and explicitly null."""
        return key in self.data and self.data[key] is None

    def get(self, key: str, kind: type, *, nullable: bool = False) -> Any:
        self._used.add(key)
        if key not in self.data:
            hint = " (use null if unknown)" if nullable else ""
            self.fail(key, f"missing required field{hint}")
            return None
        value = self.data[key]
        if value is None and nullable:
            return None
        # In Python, True/False count as ints; reject them explicitly.
        if not isinstance(value, kind) or (isinstance(value, bool) and kind is not bool):
            self.fail(key, f"expected {kind.__name__}, got {type(value).__name__}")
            return None
        return value

    def text(self, key: str, *, nullable: bool = False) -> str | None:
        value = self.get(key, str, nullable=nullable)
        if value is not None and not value.strip():
            self.fail(key, "must not be empty")
            return None
        return value

    def id(self, key: str, *, nullable: bool = False) -> str | None:
        value = self.text(key, nullable=nullable)
        if value is not None and not ID_PATTERN.match(value):
            self.fail(key, f"invalid ID {value!r}: use lowercase letters, digits and single underscores")
            return None
        return value

    def id_list(self, key: str, *, non_empty: bool = False) -> tuple[str, ...] | None:
        values = self.get(key, list)
        if values is None:
            return None
        if non_empty and not values:
            self.fail(key, "must list at least one ID")
        for i, value in enumerate(values):
            if not isinstance(value, str) or not ID_PATTERN.match(value):
                self.fail(f"{key}[{i}]", f"invalid ID {value!r}")
        return tuple(values)

    def text_list(self, key: str, *, non_empty: bool = False) -> tuple[str, ...] | None:
        values = self.get(key, list)
        if values is None:
            return None
        if non_empty and not values:
            self.fail(key, "must list at least one entry")
        for i, value in enumerate(values):
            if not isinstance(value, str) or not value.strip():
                self.fail(f"{key}[{i}]", "expected non-empty text")
        return tuple(values)

    def object_list(self, key: str, *, non_empty: bool = False) -> "list[_Fields] | None":
        values = self.get(key, list)
        if values is None:
            return None
        if non_empty and not values:
            self.fail(key, "must list at least one entry")
        objects = []
        for i, value in enumerate(values):
            if isinstance(value, dict):
                objects.append(_Fields(value, f"{self.path}.{key}[{i}]", self.problems))
            else:
                self.fail(f"{key}[{i}]", "expected a JSON object")
        return objects

    def timestamp(self, key: str, *, nullable: bool = False) -> str | None:
        value = self.text(key, nullable=nullable)
        if value is not None and not TIMESTAMP_PATTERN.match(value):
            self.fail(key, f"invalid timestamp {value!r}: expected H:MM:SS screen time")
            return None
        return value

    def url(self, key: str, *, nullable: bool = False) -> str | None:
        value = self.text(key, nullable=nullable)
        if value is not None and not value.startswith(("https://", "http://")):
            self.fail(key, f"invalid URL {value!r}: must start with https:// or http://")
            return None
        return value

    def choice(self, key: str, enum_type: type[E]) -> E | None:
        value = self.text(key)
        if value is None:
            return None
        try:
            return enum_type(value)
        except ValueError:
            options = ", ".join(m.value for m in enum_type)
            self.fail(key, f"invalid value {value!r}: must be one of {options}")
            return None

    def reject_unknown_fields(self) -> None:
        """Catches typos such as "descripton" that would otherwise be ignored."""
        for key in sorted(set(self.data) - self._used):
            self.fail(key, "unknown field")


def _parse_collection(
    raw: dict[str, Any],
    name: str,
    parse_one: Callable[[_Fields], R],
    problems: list[Problem],
) -> list[R]:
    items = raw.get(name)
    if not isinstance(items, list):
        problems.append(Problem(name, "expected a JSON list of records"))
        return []
    records = []
    for i, item in enumerate(items):
        path = f"{name}[{i}]"
        if not isinstance(item, dict):
            problems.append(Problem(path, "expected a JSON object"))
            continue
        before = len(problems)
        record = parse_one(_Fields(item, path, problems))
        # A record with problems is not kept, but the whole dataset will be
        # rejected because of those problems, so nothing is silently lost.
        if len(problems) == before:
            records.append(record)
    return records


def _parse_film(f: _Fields) -> Film:
    film = Film(id=f.id("id"), title=f.text("title"), year=f.get("year", int))
    f.reject_unknown_fields()
    return film


def _parse_character(f: _Fields) -> Character:
    character = Character(id=f.id("id"), name=f.text("name"), films=f.id_list("films", non_empty=True))
    f.reject_unknown_fields()
    return character


def _parse_source(f: _Fields) -> Source:
    kind = f.choice("kind", SourceKind)
    source = Source(
        id=f.id("id"),
        kind=kind,
        title=f.text("title"),
        url=f.url("url", nullable=True),
        film_id=f.id("film_id", nullable=True),
        note=f.text("note", nullable=True),
    )
    if kind is SourceKind.FILM:
        if f.is_null("film_id"):
            f.fail("film_id", "required for film sources")
    elif kind is SourceKind.WEB:
        if f.is_null("url"):
            f.fail("url", "required for web sources")
        if "film_id" in f.data and not f.is_null("film_id"):
            f.fail("film_id", "must be null for web sources (a web page may describe several films)")
    f.reject_unknown_fields()
    return source


def _parse_citation(f: _Fields) -> Citation:
    citation = Citation(source_id=f.id("source_id"), timestamp=f.timestamp("timestamp", nullable=True))
    f.reject_unknown_fields()
    return citation


def _parse_event(f: _Fields) -> Event:
    citations = f.object_list("sources", non_empty=True)
    event = Event(
        id=f.id("id"),
        film_id=f.id("film_id"),
        description=f.text("description"),
        characters=f.id_list("characters"),
        preceded_by=f.id_list("preceded_by"),
        location=f.text("location", nullable=True),
        requires_beliefs=_parse_requirements(f),
        sources=None if citations is None else tuple(_parse_citation(c) for c in citations),
        confidence=f.choice("confidence", Confidence),
        review_status=f.choice("review_status", ReviewStatus),
    )
    f.reject_unknown_fields()
    return event


def _parse_requirements(f: _Fields) -> tuple[BeliefRequirement, ...] | None:
    entries = f.object_list("requires_beliefs")
    if entries is None:
        return None
    requirements = []
    for entry in entries:
        requirements.append(BeliefRequirement(character=entry.id("character"), proposition=entry.id("proposition")))
        entry.reject_unknown_fields()
    return tuple(requirements)


def _parse_proposition(f: _Fields) -> Proposition:
    truth = f.choice("truth", Truth)
    proposition = Proposition(
        id=f.id("id"),
        film_id=f.id("film_id"),
        statement=f.text("statement"),
        truth=truth,
        true_from=f.id("true_from", nullable=True),
        true_until=f.id("true_until", nullable=True),
        incompatible_with=f.id_list("incompatible_with"),
    )
    if truth is not None and truth is not Truth.TRUE:
        for key in ("true_from", "true_until"):
            if key in f.data and not f.is_null(key):
                f.fail(key, f"must be null when truth is {truth.value!r}")
    f.reject_unknown_fields()
    return proposition


def _parse_mental_state(f: _Fields) -> MentalState:
    how = f.choice("how", Acquisition)
    citations = f.object_list("sources", non_empty=True)
    state = MentalState(
        id=f.id("id"),
        film_id=f.id("film_id"),
        character=f.id("character"),
        proposition=f.id("proposition"),
        attitude=f.choice("attitude", Attitude),
        how=how,
        told_by=f.id("told_by", nullable=True),
        from_event=f.id("from_event"),
        conceals_from=f.id_list("conceals_from"),
        sources=None if citations is None else tuple(_parse_citation(c) for c in citations),
        confidence=f.choice("confidence", Confidence),
        review_status=f.choice("review_status", ReviewStatus),
    )
    if how is Acquisition.TOLD and f.is_null("told_by"):
        f.fail("told_by", "required when how is 'told'")
    elif how is not None and how is not Acquisition.TOLD and "told_by" in f.data and not f.is_null("told_by"):
        f.fail("told_by", f"must be null when how is {how.value!r}")
    f.reject_unknown_fields()
    return state


def _parse_citations(f: _Fields) -> tuple[Citation, ...] | None:
    citations = f.object_list("sources", non_empty=True)
    return None if citations is None else tuple(_parse_citation(c) for c in citations)


def _parse_evidence(f: _Fields) -> Evidence:
    evidence = Evidence(
        id=f.id("id"),
        film_id=f.id("film_id"),
        kind=f.choice("kind", EvidenceKind),
        description=f.text("description"),
        created_at=f.id("created_at", nullable=True),
        discovered_at=f.id("discovered_at", nullable=True),
        discovered_by=f.id_list("discovered_by"),
        authentic=f.choice("authentic", Authenticity),
        presented_as_supporting=f.id_list("presented_as_supporting"),
        sources=_parse_citations(f),
        confidence=f.choice("confidence", Confidence),
        review_status=f.choice("review_status", ReviewStatus),
    )
    if f.is_null("discovered_at") and evidence.discovered_by:
        f.fail("discovered_by", "must be empty when discovered_at is null")
    f.reject_unknown_fields()
    return evidence


def _parse_statement(f: _Fields) -> Statement:
    statement = Statement(
        id=f.id("id"),
        film_id=f.id("film_id"),
        speaker=f.id("speaker"),
        audience=f.id_list("audience", non_empty=True),
        at_event=f.id("at_event"),
        asserts=f.id("asserts"),
        sources=_parse_citations(f),
        confidence=f.choice("confidence", Confidence),
        review_status=f.choice("review_status", ReviewStatus),
    )
    f.reject_unknown_fields()
    return statement


def _parse_finding(f: _Fields) -> Finding:
    finding_id = f.text("id")
    if finding_id is not None and not FINDING_ID_PATTERN.match(finding_id):
        f.fail("id", f"invalid finding ID {finding_id!r}: use F- followed by three digits, e.g. F-001")
    finding = Finding(
        id=finding_id,
        film_id=f.id("film_id"),
        classification=f.choice("classification", Classification),
        title=f.text("title"),
        description=f.text("description"),
        events=f.id_list("events"),
        characters=f.id_list("characters"),
        sources=_parse_citations(f),
        formal_rule=f.text("formal_rule"),
        lean_theorems=f.text_list("lean_theorems"),
        confidence=f.choice("confidence", Confidence),
        alternative_explanations=f.text_list("alternative_explanations"),
        review_status=f.choice("review_status", ReviewStatus),
    )
    f.reject_unknown_fields()
    return finding


def _parse_claim(f: _Fields) -> Claim:
    claim_id = f.text("id")
    if claim_id is not None and not CLAIM_ID_PATTERN.match(claim_id):
        f.fail("id", f"invalid claim ID {claim_id!r}: use C- followed by two digits, e.g. C-01")
    claim = Claim(
        id=claim_id,
        film_id=f.id("film_id"),
        title=f.text("title"),
        claim=f.text("claim"),
        sources=_parse_citations(f),
        check=f.choice("check", ClaimCheck),
        verdict=f.choice("verdict", ClaimVerdict),
        explanation=f.text("explanation"),
        related_records=f.id_list("related_records"),
        related_findings=f.text_list("related_findings"),
        review_status=f.choice("review_status", ReviewStatus),
    )
    f.reject_unknown_fields()
    return claim


def _check_references(dataset: Dataset, problems: list[Problem]) -> None:
    first_use: dict[str, str] = {}
    collections = (
        ("films", dataset.films),
        ("sources", dataset.sources),
        ("characters", dataset.characters),
        ("events", dataset.events),
        ("propositions", dataset.propositions),
        ("knowledge", dataset.knowledge),
        ("evidence", dataset.evidence),
        ("statements", dataset.statements),
        ("findings", dataset.findings),
        ("claims", dataset.claims),
    )
    for name, records in collections:
        for i, record in enumerate(records):
            path = f"{name}[{i}].id"
            if record.id in first_use:
                problems.append(Problem(path, f"duplicate ID {record.id!r} (first used at {first_use[record.id]})"))
            else:
                first_use[record.id] = path

    film_ids = {film.id for film in dataset.films}
    source_by_id = {s.id: s for s in dataset.sources}
    films_of_character = {c.id: set(c.films) for c in dataset.characters}
    film_of_event = {e.id: e.film_id for e in dataset.events}
    film_of_proposition = {p.id: p.film_id for p in dataset.propositions}

    def check_film(path: str, film_id: str) -> None:
        if film_id not in film_ids:
            problems.append(Problem(path, f"unknown film {film_id!r}"))

    def check_character(path: str, character_id: str, film_id: str) -> None:
        if character_id not in films_of_character:
            problems.append(Problem(path, f"unknown character {character_id!r}"))
        elif film_id not in films_of_character[character_id]:
            problems.append(Problem(path, f"character {character_id!r} is not listed as appearing in {film_id!r}"))

    def check_same_film(path: str, kind: str, ref_id: str, film_of: dict[str, str], film_id: str) -> None:
        if ref_id not in film_of:
            problems.append(Problem(path, f"unknown {kind} {ref_id!r}"))
        elif film_of[ref_id] != film_id:
            problems.append(Problem(
                path, f"{kind} {ref_id!r} belongs to {film_of[ref_id]!r}, not {film_id!r}"
            ))

    def check_citations(path: str, film_id: str, citations: tuple[Citation, ...]) -> None:
        for j, citation in enumerate(citations):
            cited = source_by_id.get(citation.source_id)
            citation_path = f"{path}.sources[{j}]"
            if cited is None:
                problems.append(Problem(citation_path, f"unknown source {citation.source_id!r}"))
            elif cited.kind is SourceKind.FILM and cited.film_id != film_id:
                problems.append(Problem(
                    citation_path,
                    f"source {cited.id!r} is the film {cited.film_id!r} but the record belongs to {film_id!r}",
                ))
            elif cited.kind is not SourceKind.FILM and citation.timestamp is not None:
                problems.append(Problem(
                    f"{citation_path}.timestamp", "timestamps are only allowed when citing a film source"
                ))

    for i, source in enumerate(dataset.sources):
        if source.film_id is not None:
            check_film(f"sources[{i}].film_id", source.film_id)

    for i, character in enumerate(dataset.characters):
        for film_id in character.films:
            check_film(f"characters[{i}].films", film_id)

    for i, event in enumerate(dataset.events):
        path = f"events[{i}]"
        check_film(f"{path}.film_id", event.film_id)
        check_citations(path, event.film_id, event.sources)
        for character_id in event.characters:
            check_character(f"{path}.characters", character_id, event.film_id)
        for earlier_id in event.preceded_by:
            if earlier_id == event.id:
                problems.append(Problem(f"{path}.preceded_by", "an event cannot precede itself"))
            elif earlier_id not in film_of_event:
                problems.append(Problem(f"{path}.preceded_by", f"unknown event {earlier_id!r}"))
            elif film_of_event[earlier_id] != event.film_id:
                problems.append(Problem(
                    f"{path}.preceded_by",
                    f"event {earlier_id!r} belongs to {film_of_event[earlier_id]!r}; "
                    "story order is only defined within one film",
                ))
        for j, requirement in enumerate(event.requires_beliefs):
            req_path = f"{path}.requires_beliefs[{j}]"
            if requirement.character not in event.characters:
                problems.append(Problem(
                    f"{req_path}.character",
                    f"{requirement.character!r} must be listed in this event's characters",
                ))
            check_same_film(
                f"{req_path}.proposition", "proposition", requirement.proposition,
                film_of_proposition, event.film_id,
            )

    for i, proposition in enumerate(dataset.propositions):
        path = f"propositions[{i}]"
        check_film(f"{path}.film_id", proposition.film_id)
        for key in ("true_from", "true_until"):
            event_id = getattr(proposition, key)
            if event_id is not None:
                check_same_film(f"{path}.{key}", "event", event_id, film_of_event, proposition.film_id)
        for other_id in proposition.incompatible_with:
            if other_id == proposition.id:
                problems.append(Problem(f"{path}.incompatible_with", "a proposition cannot be incompatible with itself"))
            else:
                check_same_film(
                    f"{path}.incompatible_with", "proposition", other_id, film_of_proposition, proposition.film_id
                )

    for i, state in enumerate(dataset.knowledge):
        path = f"knowledge[{i}]"
        check_film(f"{path}.film_id", state.film_id)
        check_character(f"{path}.character", state.character, state.film_id)
        check_same_film(f"{path}.proposition", "proposition", state.proposition, film_of_proposition, state.film_id)
        check_same_film(f"{path}.from_event", "event", state.from_event, film_of_event, state.film_id)
        if state.told_by is not None:
            if state.told_by == state.character:
                problems.append(Problem(f"{path}.told_by", "a character cannot be told something by themselves"))
            else:
                check_character(f"{path}.told_by", state.told_by, state.film_id)
        for character_id in state.conceals_from:
            check_character(f"{path}.conceals_from", character_id, state.film_id)
        check_citations(path, state.film_id, state.sources)

    for i, item in enumerate(dataset.evidence):
        path = f"evidence[{i}]"
        check_film(f"{path}.film_id", item.film_id)
        for key in ("created_at", "discovered_at"):
            event_id = getattr(item, key)
            if event_id is not None:
                check_same_film(f"{path}.{key}", "event", event_id, film_of_event, item.film_id)
        for character_id in item.discovered_by:
            check_character(f"{path}.discovered_by", character_id, item.film_id)
        for proposition_id in item.presented_as_supporting:
            check_same_film(
                f"{path}.presented_as_supporting", "proposition", proposition_id, film_of_proposition, item.film_id
            )
        check_citations(path, item.film_id, item.sources)

    characters_of_event = {e.id: set(e.characters) for e in dataset.events}
    for i, statement in enumerate(dataset.statements):
        path = f"statements[{i}]"
        check_film(f"{path}.film_id", statement.film_id)
        check_same_film(f"{path}.at_event", "event", statement.at_event, film_of_event, statement.film_id)
        check_same_film(f"{path}.asserts", "proposition", statement.asserts, film_of_proposition, statement.film_id)
        for key, character_ids in (("speaker", (statement.speaker,)), ("audience", statement.audience)):
            for character_id in character_ids:
                check_character(f"{path}.{key}", character_id, statement.film_id)
                if (statement.at_event in characters_of_event
                        and character_id not in characters_of_event[statement.at_event]):
                    problems.append(Problem(
                        f"{path}.{key}", f"{character_id!r} must be listed in event {statement.at_event!r}"
                    ))
        if statement.speaker in statement.audience:
            problems.append(Problem(f"{path}.audience", "the speaker cannot also be the audience"))
        check_citations(path, statement.film_id, statement.sources)

    for i, finding in enumerate(dataset.findings):
        path = f"findings[{i}]"
        check_film(f"{path}.film_id", finding.film_id)
        for event_id in finding.events:
            check_same_film(f"{path}.events", "event", event_id, film_of_event, finding.film_id)
        for character_id in finding.characters:
            check_character(f"{path}.characters", character_id, finding.film_id)
        check_citations(path, finding.film_id, finding.sources)

    film_of_record = {
        r.id: r.film_id for r in (*dataset.events, *dataset.knowledge, *dataset.evidence, *dataset.statements)
    }
    for i, claim in enumerate(dataset.claims):
        path = f"claims[{i}]"
        check_film(f"{path}.film_id", claim.film_id)
        for record_id in claim.related_records:
            check_same_film(f"{path}.related_records", "record", record_id, film_of_record, claim.film_id)
        check_citations(path, claim.film_id, claim.sources)


def _ordering_facts(dataset: Dataset) -> dict[str, tuple[list[str], list[tuple[str, str]]]]:
    """For each film: its event IDs, and its (earlier, later) story-order facts."""
    per_film: dict[str, tuple[list[str], list[tuple[str, str]]]] = {film.id: ([], []) for film in dataset.films}
    for event in dataset.events:
        events, facts = per_film[event.film_id]
        events.append(event.id)
        facts.extend((earlier_id, event.id) for earlier_id in event.preceded_by)
    return per_film


def build_timelines(dataset: Dataset) -> dict[str, Timeline]:
    """One story-time timeline per film, containing every event of that film.

    Only call this on a dataset that passed validation (so it has no cycles).
    """
    return {
        film_id: Timeline(facts, events=events)
        for film_id, (events, facts) in _ordering_facts(dataset).items()
    }


def _check_story_order(dataset: Dataset, problems: list[Problem]) -> None:
    """Reject cycles, which Lean's `cycle_means_inconsistent` proves impossible."""
    timelines: dict[str, Timeline] = {}
    for film_id, (events, facts) in _ordering_facts(dataset).items():
        try:
            timelines[film_id] = Timeline(facts, events=events)
        except ImpossibleOrderingError as exc:
            problems.append(Problem(f"events (film {film_id!r})", f"impossible story order: {exc}"))

    for i, proposition in enumerate(dataset.propositions):
        timeline = timelines.get(proposition.film_id)
        start, end = proposition.true_from, proposition.true_until
        if timeline is None or start is None or end is None:
            continue
        if start == end or timeline.happens_before(end, start):
            problems.append(Problem(
                f"propositions[{i}].true_until",
                f"{end!r} does not come after true_from {start!r} in story time",
            ))
