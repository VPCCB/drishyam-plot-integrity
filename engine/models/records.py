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


@dataclass(frozen=True)
class SourceRef:
    """Where in a film a fact can be checked."""

    film_id: str
    timestamp: str  # screen time, H:MM:SS


@dataclass(frozen=True)
class Event:
    id: str
    film_id: str
    description: str
    characters: tuple[str, ...]
    preceded_by: tuple[str, ...]  # events that happen earlier in *story* time
    location: str | None  # None = unknown
    source: SourceRef
    confidence: Confidence
    review_status: ReviewStatus


@dataclass(frozen=True)
class Dataset:
    films: tuple[Film, ...]
    characters: tuple[Character, ...]
    events: tuple[Event, ...]
