import pytest
from dataset_utils import REQUIRED_COLUMNS, create_dataset, get_best_slot, validate_dataset


def test_dataset_has_rows_and_columns():
    data = create_dataset(n_rows=120)
    assert len(data) == 120
    assert list(data.columns) == REQUIRED_COLUMNS


def test_same_seed_gives_same_dataset():
    assert create_dataset(seed=7).equals(create_dataset(seed=7))


def test_row_minimum():
    with pytest.raises(ValueError):
        create_dataset(n_rows=99)


def test_negative_likes_rejected():
    data = create_dataset()
    data.loc[0, "likes"] = -1
    with pytest.raises(ValueError):
        validate_dataset(data)


def test_best_slot():
    data = create_dataset()
    data.loc[0, ["posted_at", "likes"]] = ["2026-01-05 09:00:00", 10**7]
    assert get_best_slot(validate_dataset(data))["best_time"] == "Monday at 9 AM"
