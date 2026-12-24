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
    Character,
    Confidence,
    Dataset,
    Event,
    Film,
    ReviewStatus,
    SourceRef,
)
from engine.timeline import ImpossibleOrderingError, Timeline

ID_PATTERN = re.compile(r"^[a-z0-9]+(_[a-z0-9]+)*$")
TIMESTAMP_PATTERN = re.compile(r"^\d{1,2}:[0-5]\d:[0-5]\d$")
COLLECTIONS = ("films", "characters", "events")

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
    """Read films.json, characters.json and events.json from `directory`."""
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
    films = _parse_collection(raw, "films", _parse_film, problems)
    characters = _parse_collection(raw, "characters", _parse_character, problems)
    events = _parse_collection(raw, "events", _parse_event, problems)

    # Later checks assume each record is individually well-formed.
    if not problems:
        _check_references(films, characters, events, problems)
    if not problems:
        _check_story_order(events, problems)

    if problems:
        raise DatasetError(problems)
    return Dataset(tuple(films), tuple(characters), tuple(events))


class _Fields:
    """Reads fields from one JSON object, recording a Problem for each bad one."""

    def __init__(self, data: dict[str, Any], path: str, problems: list[Problem]) -> None:
        self.data = data
        self.path = path
        self.problems = problems
        self._used: set[str] = set()

    def _fail(self, key: str, message: str) -> None:
        self.problems.append(Problem(f"{self.path}.{key}", message))

    def get(self, key: str, kind: type, *, nullable: bool = False) -> Any:
        self._used.add(key)
        if key not in self.data:
            hint = " (use null if unknown)" if nullable else ""
            self._fail(key, f"missing required field{hint}")
            return None
        value = self.data[key]
        if value is None and nullable:
            return None
        # In Python, True/False count as ints; reject them explicitly.
        if not isinstance(value, kind) or (isinstance(value, bool) and kind is not bool):
            self._fail(key, f"expected {kind.__name__}, got {type(value).__name__}")
            return None
        return value

    def text(self, key: str, *, nullable: bool = False) -> str | None:
        value = self.get(key, str, nullable=nullable)
        if value is not None and not value.strip():
            self._fail(key, "must not be empty")
            return None
        return value

    def id(self, key: str) -> str | None:
        value = self.text(key)
        if value is not None and not ID_PATTERN.match(value):
            self._fail(key, f"invalid ID {value!r}: use lowercase letters, digits and single underscores")
            return None
        return value

    def id_list(self, key: str, *, non_empty: bool = False) -> tuple[str, ...] | None:
        values = self.get(key, list)
        if values is None:
            return None
        if non_empty and not values:
            self._fail(key, "must list at least one ID")
        for i, value in enumerate(values):
            if not isinstance(value, str) or not ID_PATTERN.match(value):
                self._fail(f"{key}[{i}]", f"invalid ID {value!r}")
        return tuple(values)

    def timestamp(self, key: str) -> str | None:
        value = self.text(key)
        if value is not None and not TIMESTAMP_PATTERN.match(value):
            self._fail(key, f"invalid timestamp {value!r}: expected H:MM:SS screen time")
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
            self._fail(key, f"invalid value {value!r}: must be one of {options}")
            return None

    def nested(self, key: str) -> "_Fields | None":
        value = self.get(key, dict)
        return None if value is None else _Fields(value, f"{self.path}.{key}", self.problems)

    def reject_unknown_fields(self) -> None:
        """Catches typos such as "descripton" that would otherwise be ignored."""
        for key in sorted(set(self.data) - self._used):
            self._fail(key, "unknown field")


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


def _parse_source(f: _Fields) -> SourceRef:
    source = SourceRef(film_id=f.id("film_id"), timestamp=f.timestamp("timestamp"))
    f.reject_unknown_fields()
    return source


def _parse_event(f: _Fields) -> Event:
    source_fields = f.nested("source")
    event = Event(
        id=f.id("id"),
        film_id=f.id("film_id"),
        description=f.text("description"),
        characters=f.id_list("characters"),
        preceded_by=f.id_list("preceded_by"),
        location=f.text("location", nullable=True),
        source=_parse_source(source_fields) if source_fields else None,
        confidence=f.choice("confidence", Confidence),
        review_status=f.choice("review_status", ReviewStatus),
    )
    f.reject_unknown_fields()
    return event


def _check_references(
    films: list[Film],
    characters: list[Character],
    events: list[Event],
    problems: list[Problem],
) -> None:
    first_use: dict[str, str] = {}
    for name, records in (("films", films), ("characters", characters), ("events", events)):
        for i, record in enumerate(records):
            path = f"{name}[{i}].id"
            if record.id in first_use:
                problems.append(Problem(path, f"duplicate ID {record.id!r} (first used at {first_use[record.id]})"))
            else:
                first_use[record.id] = path

    film_ids = {film.id for film in films}
    films_of_character = {c.id: set(c.films) for c in characters}
    film_of_event = {e.id: e.film_id for e in events}

    for i, character in enumerate(characters):
        for film_id in character.films:
            if film_id not in film_ids:
                problems.append(Problem(f"characters[{i}].films", f"unknown film {film_id!r}"))

    for i, event in enumerate(events):
        path = f"events[{i}]"
        if event.film_id not in film_ids:
            problems.append(Problem(f"{path}.film_id", f"unknown film {event.film_id!r}"))
        if event.source.film_id != event.film_id:
            problems.append(Problem(
                f"{path}.source.film_id",
                f"source is from {event.source.film_id!r} but the event belongs to {event.film_id!r}",
            ))
        for character_id in event.characters:
            if character_id not in films_of_character:
                problems.append(Problem(f"{path}.characters", f"unknown character {character_id!r}"))
            elif event.film_id not in films_of_character[character_id]:
                problems.append(Problem(
                    f"{path}.characters",
                    f"character {character_id!r} is not listed as appearing in {event.film_id!r}",
                ))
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


def _check_story_order(events: list[Event], problems: list[Problem]) -> None:
    """Reject cycles, which Lean's `cycle_means_inconsistent` proves impossible."""
    facts_by_film: dict[str, list[tuple[str, str]]] = {}
    for event in events:
        facts = facts_by_film.setdefault(event.film_id, [])
        facts.extend((earlier_id, event.id) for earlier_id in event.preceded_by)
    for film_id, facts in facts_by_film.items():
        try:
            Timeline(facts)
        except ImpossibleOrderingError as exc:
            problems.append(Problem(f"events (film {film_id!r})", f"impossible story order: {exc}"))
