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
class BeliefRequirement:
    """To take part in an event as described, `character` must hold a belief about `proposition`."""

    character: str
    proposition: str


@dataclass(frozen=True)
class Event:
    id: str
    film_id: str
    description: str
    characters: tuple[str, ...]
    preceded_by: tuple[str, ...]  # events that happen earlier in *story* time
    location: str | None  # None = unknown
    requires_beliefs: tuple[BeliefRequirement, ...]
    sources: tuple[Citation, ...]  # at least one
    confidence: Confidence
    review_status: ReviewStatus


class Truth(str, Enum):
    """What the story establishes (what the audience is shown), not what characters think."""

    TRUE = "true"  # true from `true_from` until `true_until`
    FALSE = "false"  # never true in the story
    UNKNOWN = "unknown"  # the story does not settle it


@dataclass(frozen=True)
class Proposition:
    id: str
    film_id: str
    statement: str
    truth: Truth
    true_from: str | None  # event ID; None = from the start of the story
    true_until: str | None  # event ID at which it stops being true; None = never stops
    incompatible_with: tuple[str, ...]  # propositions that cannot be true together with this one


class Attitude(str, Enum):
    BELIEVES = "believes"
    SUSPECTS = "suspects"


class Acquisition(str, Enum):
    """How a character came to hold a mental state."""

    WITNESSED = "witnessed"  # saw it happen; must be present at `from_event`
    PARTICIPATED = "participated"  # took part; must be present at `from_event`
    TOLD = "told"  # informed by `told_by`, who must have held it earlier
    INFERRED = "inferred"  # worked it out themselves


@dataclass(frozen=True)
class MentalState:
    """A character's attitude towards a proposition, held from `from_event` onwards.

    "Knows" is never recorded directly: it is derived when a belief is held about
    a proposition that is true at that moment (rule K1).
    """

    id: str
    film_id: str
    character: str
    proposition: str
    attitude: Attitude
    how: Acquisition
    told_by: str | None  # required when how == TOLD, otherwise None
    from_event: str
    conceals_from: tuple[str, ...]
    sources: tuple[Citation, ...]
    confidence: Confidence
    review_status: ReviewStatus


class EvidenceKind(str, Enum):
    PHYSICAL = "physical"  # an object, e.g. a car or remains
    DOCUMENTARY = "documentary"  # tickets, bills, registers
    RECORDING = "recording"  # CCTV, phone records


class Authenticity(str, Enum):
    """Whether the evidence is what it appears to be, separate from what it is used to prove."""

    GENUINE = "genuine"
    FABRICATED = "fabricated"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Evidence:
    id: str
    film_id: str
    kind: EvidenceKind
    description: str
    created_at: str | None  # event at which it came into existence; None = unknown
    discovered_at: str | None  # event at which investigators found it; None = never / unknown
    discovered_by: tuple[str, ...]  # must be empty when discovered_at is None
    authentic: Authenticity
    presented_as_supporting: tuple[str, ...]  # propositions it is used to support
    sources: tuple[Citation, ...]
    confidence: Confidence
    review_status: ReviewStatus


@dataclass(frozen=True)
class Statement:
    """A character asserting a proposition to others at an event (testimony, claims)."""

    id: str
    film_id: str
    speaker: str
    audience: tuple[str, ...]
    at_event: str
    asserts: str  # proposition ID
    sources: tuple[Citation, ...]
    confidence: Confidence
    review_status: ReviewStatus


class Classification(str, Enum):
    """The finding classes from the project specification."""

    VERIFIED_CONSISTENCY = "verified consistency"
    FORMAL_VIOLATION = "formal violation"
    POTENTIAL_CONTRADICTION = "potential contradiction"
    UNRESOLVED = "unresolved"
    INSUFFICIENT_EVIDENCE = "insufficient evidence"


@dataclass(frozen=True)
class Finding:
    id: str  # curated findings: "F-001"; automatic ones: "A:<topic>"
    film_id: str
    classification: Classification
    title: str
    description: str
    events: tuple[str, ...]
    characters: tuple[str, ...]
    sources: tuple[Citation, ...]
    formal_rule: str
    lean_theorems: tuple[str, ...]  # fully qualified Lean names; may be empty
    confidence: Confidence
    alternative_explanations: tuple[str, ...]
    review_status: ReviewStatus


class ClaimCheck(str, Enum):
    """What kind of check a claimed plot hole needs."""

    TIMELINE = "timeline"
    KNOWLEDGE = "knowledge"
    EVIDENCE = "evidence"
    CALENDAR = "calendar"
    PLAUSIBILITY = "plausibility"  # real-world police, forensic or physical practice
    MOTIVATION = "motivation"
    VISUAL_CONTINUITY = "visual continuity"  # filming continuity between shots


class ClaimVerdict(str, Enum):
    SUPPORTED = "supported"  # the engines flag the same problem
    REFUTED = "refuted"  # the data or the film contradicts the claim
    UNRESOLVED = "unresolved"
    OUTSIDE_FORMAL_SCOPE = "outside formal scope"  # a logic model of the story cannot settle it


@dataclass(frozen=True)
class Claim:
    """A plot hole claimed by critics or viewers, and how the project assesses it."""

    id: str  # "C-01"
    film_id: str
    title: str
    claim: str
    sources: tuple[Citation, ...]  # where the claim was made
    check: ClaimCheck
    verdict: ClaimVerdict
    explanation: str
    related_records: tuple[str, ...]  # events, beliefs, evidence or statements
    related_findings: tuple[str, ...]  # finding IDs, including automatic ones such as "A:..."
    review_status: ReviewStatus


@dataclass(frozen=True)
class Dataset:
    films: tuple[Film, ...]
    sources: tuple[Source, ...]
    characters: tuple[Character, ...]
    events: tuple[Event, ...]
    propositions: tuple[Proposition, ...]
    knowledge: tuple[MentalState, ...]
    evidence: tuple[Evidence, ...]
    statements: tuple[Statement, ...]
    findings: tuple[Finding, ...]  # curated by humans; automatic findings are computed
    claims: tuple[Claim, ...]
