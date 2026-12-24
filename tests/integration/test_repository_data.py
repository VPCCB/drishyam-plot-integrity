from pathlib import Path

from engine.models import load_dataset

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def test_repository_data_is_valid():
    dataset = load_dataset(DATA_DIR)
    assert {film.id for film in dataset.films} == {"drishyam_1", "drishyam_2", "drishyam_3"}
