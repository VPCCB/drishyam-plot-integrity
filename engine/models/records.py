"""Typed records for the knowledge base. See docs/data_model.md."""

from dataclasses import dataclass
from enum import Enum


class Confidence(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ReviewStatus(str, Enum):
    DRAFT = "draft"  # not yet checked by a human (e.g. AI-extracted)
    REVIEWED = "reviewed"  # checked by a human against the film


@dataclass(frozen=True)
class Film:
    id: str
    title: str
    year: int


@dataclass(frozen=True)
class Character:
    id: str
    name: str
    films: tuple[str, ...]  # films this character appears in


class SourceKind(str, Enum):
    FILM = "film"  # the film itself (watched directly)
    WEB = "web"  # an online page such as a plot summary or review


@dataclass(frozen=True)
class Source:
    id: str
    kind: SourceKind
    title: str
    url: str | None  # web: the page (required); film: the reference version timestamps refer to (optional)
    film_id: str | None  # required for film sources, None for web sources
    note: str | None  # e.g. reliability caveats


@dataclass(frozen=True)
class Citation:
    """A reference from a record to a source that supports it."""

    source_id: str
    timestamp: str | None  # screen time H:MM:SS; only for film sources


@dataclass(frozen=True)
class Event:
    id: str
    film_id: str
    description: str
    characters: tuple[str, ...]
    preceded_by: tuple[str, ...]  # events that happen earlier in *story* time
    location: str | None  # None = unknown
    sources: tuple[Citation, ...]  # at least one
    confidence: Confidence
    review_status: ReviewStatus


@dataclass(frozen=True)
class Dataset:
    films: tuple[Film, ...]
    sources: tuple[Source, ...]
    characters: tuple[Character, ...]
    events: tuple[Event, ...]
