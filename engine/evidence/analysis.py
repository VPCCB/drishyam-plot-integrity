"""Evidence and testimony: verdicts and the evidence rules.

Rules (see docs/formal_rules.md):
* E1: a statement is false if what it asserts is false at the start of its event.
* E2: a false statement is a *lie* if the speaker already believes something
      incompatible with it, and an *honest mistake* if the speaker believes it.
* E3: evidence is *misleading* when it is presented as supporting a proposition
      that is false, whether the evidence itself is genuine or fabricated.
* E4: evidence cannot be discovered before it was created.

E1-E3 describe the story (characters lie; evidence misleads). Only E4
violations are reported as issues, because they may be real plot holes.
"""

from collections import defaultdict
from dataclasses import dataclass
from enum import Enum

from engine.knowledge import KnowledgeAnalysis
from engine.models import Attitude, Dataset, Evidence, Statement, Truth


class Verdict(str, Enum):
    TRUE = "true"
    LIE = "lie"
    HONEST_MISTAKE = "honest mistake"
    FALSE_UNEXPLAINED = "false; speaker's belief not recorded"
    UNSETTLED = "truth not settled by the recorded story order"


@dataclass(frozen=True)
class EvidenceIssue:
    rule: str
    record_id: str
    message: str

    def __str__(self) -> str:
        return f"[{self.rule}] {self.record_id}: {self.message}"


@dataclass(frozen=True)
class Support:
    """One piece of evidence or testimony supporting a proposition."""

    record_id: str
    kind: str  # "evidence" or "statement"
    detail: str  # authenticity of evidence, or verdict of a statement


class EvidenceAnalysis:
    """Expects a dataset that passed validation."""

    def __init__(self, dataset: Dataset, knowledge: KnowledgeAnalysis | None = None) -> None:
        self.dataset = dataset
        self.knowledge = knowledge or KnowledgeAnalysis(dataset)
        self._incompatible: dict[str, set[str]] = defaultdict(set)
        for proposition in dataset.propositions:
            for other in proposition.incompatible_with:
                # Incompatibility is symmetric, so it only needs to be recorded once.
                self._incompatible[proposition.id].add(other)
                self._incompatible[other].add(proposition.id)

    def verdict(self, statement: Statement) -> Verdict:
        truth = self.knowledge.truth_at(statement.asserts, statement.at_event)
        if truth is Truth.TRUE:
            return Verdict.TRUE
        if truth is Truth.UNKNOWN:
            return Verdict.UNSETTLED
        if any(self._believes(statement.speaker, other, statement.at_event)
               for other in self._incompatible[statement.asserts]):
            return Verdict.LIE
        if self._believes(statement.speaker, statement.asserts, statement.at_event):
            return Verdict.HONEST_MISTAKE
        return Verdict.FALSE_UNEXPLAINED

    def _believes(self, character_id: str, proposition_id: str, event_id: str) -> bool:
        states = self.knowledge.held_states(character_id, proposition_id, event_id)
        return any(s.attitude is Attitude.BELIEVES for s in states)

    def evaluation_event(self, evidence: Evidence) -> str | None:
        """Evidence is judged when it is discovered, or else when it is created."""
        return evidence.discovered_at or evidence.created_at

    def misleading_for(self, evidence: Evidence) -> list[str]:
        """E3: the propositions this evidence is presented as supporting that are false."""
        event_id = self.evaluation_event(evidence)
        if event_id is None:
            return []
        return [
            proposition_id for proposition_id in evidence.presented_as_supporting
            if self.knowledge.truth_at(proposition_id, event_id) is Truth.FALSE
        ]

    def support_report(self) -> dict[str, list[Support]]:
        """For each proposition, every piece of evidence and testimony supporting it."""
        report: dict[str, list[Support]] = defaultdict(list)
        for item in self.dataset.evidence:
            for proposition_id in item.presented_as_supporting:
                report[proposition_id].append(Support(item.id, "evidence", item.authentic.value))
        for statement in self.dataset.statements:
            report[statement.asserts].append(Support(statement.id, "statement", self.verdict(statement).value))
        return dict(report)

    def issues(self) -> list[EvidenceIssue]:
        """E4: evidence discovered before it existed."""
        issues = []
        for item in self.dataset.evidence:
            if item.created_at is None or item.discovered_at is None:
                continue
            if self.knowledge.happens_before(item.discovered_at, item.created_at):
                issues.append(EvidenceIssue(
                    "E4", item.id,
                    f"discovered at {item.discovered_at!r}, before it was created at {item.created_at!r}",
                ))
        return issues
