"""Character knowledge: derived mental status and the knowledge rules.

Rules (see docs/formal_rules.md):
* K1: a character *knows* a proposition at an event only if they believe it and
      it is true at that event. "Knows" is derived, never recorded.
* K2: an event that requires a character to hold a belief must happen after
      the event where the character acquired it.
* K3: every mental state needs an origin: a witness or participant must be
      present at the event; a character who was told must have been told by
      someone who held the belief strictly earlier.

Everything is evaluated at the *start* of an event: what an event changes
(truth or beliefs) only counts for later events.

K2 and K3 violations are reported as issues to review, not rejected as invalid
data: a violation might be a real plot hole.
"""

from collections import defaultdict
from dataclasses import dataclass
from enum import Enum

from engine.models import Acquisition, Attitude, Dataset, MentalState, Truth, build_timelines


class Status(str, Enum):
    KNOWS = "knows"  # believes, and it is true at that moment (K1)
    FALSE_BELIEF = "false belief"  # believes, but it is false at that moment
    UNSETTLED_BELIEF = "belief of unsettled truth"  # believes; story order does not settle the truth
    SUSPECTS = "suspects"
    NO_STATE = "no recorded belief"


@dataclass(frozen=True)
class KnowledgeIssue:
    rule: str  # "K2" or "K3"
    record_id: str  # the event or mental state concerned
    message: str

    def __str__(self) -> str:
        return f"[{self.rule}] {self.record_id}: {self.message}"


class KnowledgeAnalysis:
    """Answers questions about mental states. Expects a dataset that passed validation."""

    def __init__(self, dataset: Dataset) -> None:
        self.dataset = dataset
        self._timelines = build_timelines(dataset)
        self._events = {e.id: e for e in dataset.events}
        self._propositions = {p.id: p for p in dataset.propositions}
        self._states: dict[tuple[str, str], list[MentalState]] = defaultdict(list)
        for state in dataset.knowledge:
            self._states[(state.character, state.proposition)].append(state)

    def happens_before(self, a: str, b: str) -> bool:
        """True if the recorded story order places event `a` strictly before event `b`."""
        return self._timelines[self._events[a].film_id].happens_before(a, b)

    def _before(self, a: str, b: str) -> bool:
        return self.happens_before(a, b)

    def _at_or_before(self, a: str, b: str) -> bool:
        return a == b or self._before(a, b)

    def truth_at(self, proposition_id: str, event_id: str) -> Truth:
        """Truth at the *start* of `event_id`.

        `true_from` makes a proposition true as a result of that event, so it holds
        only for later events; `true_until` ends it, so it still holds at the start
        of that event. Three-valued: UNKNOWN when the recorded story order does not
        settle it.
        """
        proposition = self._propositions[proposition_id]
        if proposition.film_id != self._events[event_id].film_id:
            raise ValueError(f"{proposition_id!r} and {event_id!r} belong to different films")
        if proposition.truth is not Truth.TRUE:
            return proposition.truth
        start, end = proposition.true_from, proposition.true_until
        started = start is None or self._before(start, event_id)
        not_yet = start is not None and self._at_or_before(event_id, start)
        ongoing = end is None or self._at_or_before(event_id, end)
        over = end is not None and self._before(end, event_id)
        if started and ongoing:
            return Truth.TRUE
        if not_yet or over:
            return Truth.FALSE
        return Truth.UNKNOWN

    def held_states(self, character_id: str, proposition_id: str, event_id: str) -> list[MentalState]:
        """Mental states held at the *start* of `event_id`: acquired strictly earlier.

        Beliefs are never forgotten. Something learned during an event counts
        only for later events.
        """
        return [
            state for state in self._states[(character_id, proposition_id)]
            if self._before(state.from_event, event_id)
        ]

    def status(self, character_id: str, proposition_id: str, event_id: str) -> Status:
        states = self.held_states(character_id, proposition_id, event_id)
        if not states:
            return Status.NO_STATE
        if not any(s.attitude is Attitude.BELIEVES for s in states):
            return Status.SUSPECTS
        truth = self.truth_at(proposition_id, event_id)
        if truth is Truth.TRUE:
            return Status.KNOWS
        if truth is Truth.FALSE:
            return Status.FALSE_BELIEF
        return Status.UNSETTLED_BELIEF

    def issues(self) -> list[KnowledgeIssue]:
        return self._check_requirements() + self._check_origins()

    def _check_requirements(self) -> list[KnowledgeIssue]:
        """K2: required beliefs must be held when the event happens."""
        issues = []
        for event in self.dataset.events:
            for requirement in event.requires_beliefs:
                if not self.held_states(requirement.character, requirement.proposition, event.id):
                    issues.append(KnowledgeIssue(
                        "K2", event.id,
                        f"{requirement.character!r} needs a belief about {requirement.proposition!r}, "
                        "but has not acquired one before this event",
                    ))
        return issues

    def _check_origins(self) -> list[KnowledgeIssue]:
        """K3: every mental state has an explained origin."""
        issues = []
        for state in self.dataset.knowledge:
            event = self._events[state.from_event]
            if state.how in (Acquisition.WITNESSED, Acquisition.PARTICIPATED):
                if state.character not in event.characters:
                    issues.append(KnowledgeIssue(
                        "K3", state.id,
                        f"{state.character!r} {state.how.value} {event.id!r} but is not listed in that event",
                    ))
            elif state.how is Acquisition.TOLD:
                teller_states = self._states[(state.told_by, state.proposition)]
                if not any(self._before(t.from_event, state.from_event) for t in teller_states):
                    issues.append(KnowledgeIssue(
                        "K3", state.id,
                        f"told by {state.told_by!r}, who holds no belief about {state.proposition!r} "
                        f"before {state.from_event!r}",
                    ))
            # INFERRED is an origin in its own right; reviewers should check the reasoning.
        return issues
