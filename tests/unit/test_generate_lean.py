"""Tests for the helper functions that find story-order chains for Lean."""

import pytest

from engine.models import load_dataset
from scripts.generate_lean import OUTPUT, REPO_ROOT, before_proof, find_path, generate, topological_times

FACTS = [("e1", "e2"), ("e2", "e3"), ("e1", "e4"), ("e4", "e3")]


def test_topological_times_respect_every_fact():
    times = topological_times(["e1", "e2", "e3", "e4"], FACTS)
    assert all(times[a] < times[b] for a, b in FACTS)


def test_find_path_follows_recorded_facts():
    path = find_path(FACTS, "e1", "e3")
    assert path[0] == "e1" and path[-1] == "e3" and len(path) == 3
    assert all(step in FACTS for step in zip(path, path[1:]))


def test_find_path_refuses_unrelated_events():
    with pytest.raises(ValueError, match="no story-order chain"):
        find_path(FACTS, "e3", "e1")


def test_before_proof_has_one_fact_per_step():
    proof = before_proof(["e1", "e2", "e3"])
    assert proof.count(".fact") == 2 and proof.count(".trans") == 1


def test_generated_lean_file_is_up_to_date():
    """The committed Lean file must match the current data (regenerate if this fails)."""
    assert OUTPUT.read_text(encoding="utf-8") == generate(load_dataset(REPO_ROOT / "data"))
