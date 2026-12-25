"""Placeholder datasets for tests. Films, characters and events are made up."""


def event(event_id, film_id, *, characters=("char_x",), preceded_by=(), location=None, requires=()):
    return {
        "id": event_id,
        "film_id": film_id,
        "description": f"Placeholder event {event_id}",
        "characters": list(characters),
        "preceded_by": list(preceded_by),
        "location": location,
        "requires_beliefs": [{"character": c, "proposition": p} for c, p in requires],
        "sources": [
            {"source_id": f"src_{film_id}", "timestamp": "0:01:00"},
            {"source_id": "src_web", "timestamp": None},
        ],
        "confidence": "high",
        "review_status": "reviewed",
    }


def proposition(prop_id, film_id, *, truth="true", true_from=None, true_until=None, incompatible_with=()):
    return {"id": prop_id, "film_id": film_id, "statement": f"Placeholder proposition {prop_id}",
            "truth": truth, "true_from": true_from, "true_until": true_until,
            "incompatible_with": list(incompatible_with)}


def evidence(evidence_id, film_id, *, created_at=None, discovered_at=None, discovered_by=(),
             authentic="genuine", supports=()):
    return {"id": evidence_id, "film_id": film_id, "kind": "documentary",
            "description": f"Placeholder evidence {evidence_id}", "created_at": created_at,
            "discovered_at": discovered_at, "discovered_by": list(discovered_by), "authentic": authentic,
            "presented_as_supporting": list(supports), "sources": [{"source_id": "src_web", "timestamp": None}],
            "confidence": "medium", "review_status": "draft"}


def statement(statement_id, film_id, speaker, audience, at_event, asserts):
    return {"id": statement_id, "film_id": film_id, "speaker": speaker, "audience": list(audience),
            "at_event": at_event, "asserts": asserts, "sources": [{"source_id": "src_web", "timestamp": None}],
            "confidence": "medium", "review_status": "draft"}


def mental_state(state_id, film_id, character, prop_id, from_event, *,
                 attitude="believes", how="witnessed", told_by=None, conceals_from=()):
    return {"id": state_id, "film_id": film_id, "character": character, "proposition": prop_id,
            "attitude": attitude, "how": how, "told_by": told_by, "from_event": from_event,
            "conceals_from": list(conceals_from), "sources": [{"source_id": "src_web", "timestamp": None}],
            "confidence": "medium", "review_status": "draft"}


def film_source(film_id):
    return {"id": f"src_{film_id}", "kind": "film", "title": f"The film {film_id}",
            "url": None, "film_id": film_id, "note": None}


def valid_raw():
    return {
        "films": [
            {"id": "film_a", "title": "Film A", "year": 2000},
            {"id": "film_b", "title": "Film B", "year": 2001},
        ],
        "sources": [
            film_source("film_a"),
            film_source("film_b"),
            {"id": "src_web", "kind": "web", "title": "A plot summary",
             "url": "https://example.org/plot", "film_id": None, "note": "Placeholder"},
        ],
        "characters": [
            {"id": "char_x", "name": "Character X", "films": ["film_a", "film_b"]},
            {"id": "char_y", "name": "Character Y", "films": ["film_a"]},
        ],
        "events": [
            event("a_e1", "film_a"),
            event("a_e2", "film_a", characters=["char_x", "char_y"], preceded_by=["a_e1"], location="Place P",
                  requires=[("char_x", "a_p1")]),
            event("b_e1", "film_b"),
        ],
        "propositions": [
            proposition("a_p1", "film_a", true_from="a_e1", true_until="a_e2"),
        ],
        "knowledge": [
            mental_state("a_k1", "film_a", "char_x", "a_p1", "a_e1", conceals_from=["char_y"]),
        ],
        "evidence": [
            evidence("a_ev1", "film_a", created_at="a_e1", discovered_at="a_e2", discovered_by=["char_y"],
                     supports=["a_p1"]),
        ],
        "statements": [
            statement("a_s1", "film_a", "char_x", ["char_y"], "a_e2", "a_p1"),
        ],
        "findings": [
            finding("F-001", "film_a", events=["a_e1"], characters=["char_x"]),
        ],
        "claims": [
            {"id": "C-01", "film_id": "film_a", "title": "Placeholder claim", "claim": "Something seems wrong.",
             "sources": [{"source_id": "src_web", "timestamp": None}], "check": "knowledge",
             "verdict": "refuted", "explanation": "Placeholder explanation.", "related_records": ["a_e1"],
             "related_findings": [], "review_status": "draft"},
        ],
    }


def finding(finding_id, film_id, *, events=(), characters=(), classification="formal violation"):
    return {"id": finding_id, "film_id": film_id, "classification": classification,
            "title": f"Placeholder finding {finding_id}", "description": "Placeholder description.",
            "events": list(events), "characters": list(characters),
            "sources": [{"source_id": "src_web", "timestamp": None}],
            "formal_rule": "Placeholder rule.", "lean_theorems": [], "confidence": "medium",
            "alternative_explanations": ["Placeholder alternative."], "review_status": "draft"}
