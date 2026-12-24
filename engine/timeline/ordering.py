"""Story-time "happens before" reasoning.

A timeline is built from explicit facts of the form "event A happens before
event B" in *story time* (not screen time). From those facts we can derive new
ones: if A is before B and B is before C, then A is before C (transitivity).
The same rule is proved formally in lean/Drishyam/Timeline.lean.

A set of facts is impossible if it implies an event happens before itself,
e.g. A before B and B before A. We reject such timelines.
"""

from collections.abc import Iterable


class ImpossibleOrderingError(ValueError):
    """Raised when ordering facts imply an event happens before itself."""


class Timeline:
    def __init__(self, before_facts: Iterable[tuple[str, str]], events: Iterable[str] = ()) -> None:
        """`events` registers events that may have no ordering facts yet."""
        self._next: dict[str, set[str]] = {event: set() for event in events}
        for earlier, later in before_facts:
            if earlier == later:
                raise ImpossibleOrderingError(f"{earlier!r} cannot happen before itself")
            self._next.setdefault(earlier, set()).add(later)
            self._next.setdefault(later, set())

        cycle_event = self._find_cycle()
        if cycle_event is not None:
            raise ImpossibleOrderingError(
                f"ordering facts imply {cycle_event!r} happens before itself"
            )

    @property
    def events(self) -> frozenset[str]:
        return frozenset(self._next)

    def happens_before(self, a: str, b: str) -> bool:
        """True if the facts (directly or via a chain) place `a` before `b`.

        False means "not derivable from the facts", which is NOT the same as
        "b happens before a": the order may simply be unknown.
        """
        for event in (a, b):
            if event not in self._next:
                raise KeyError(f"unknown event {event!r}")
        return b in self._reachable_from(a)

    def _reachable_from(self, start: str) -> set[str]:
        seen: set[str] = set()
        stack = list(self._next[start])
        while stack:
            event = stack.pop()
            if event not in seen:
                seen.add(event)
                stack.extend(self._next[event])
        return seen

    def _find_cycle(self) -> str | None:
        return next((e for e in self._next if e in self._reachable_from(e)), None)
