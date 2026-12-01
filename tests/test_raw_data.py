"""What should the raw data look like? Run from the repo root:  pytest -v tests/test_raw_data.py"""
import pytest
from cleaning import load_raw


@pytest.fixture(scope="module")
def raw():
    return load_raw()


# example 1: a test that passes
def test_churn_is_binary(raw):
    assert set(raw["churn"].unique()) <= {0, 1}


# example 2: a test that fails, and says how badly in its message
def test_customer_id_unique(raw):
    n = raw["customer_id"].is_duplicated().sum()
    assert n == 0, f"{n} rows share a customer_id"


# step 1: ages are plausible
# --
def test_age_is_in_valid_range(raw):
    ages = raw["age"]
    valid_ages = ages.is_between(18, 100).fill_null(False)
    invalid_count = (~valid_ages).sum()
    assert invalid_count == 0, (
        f"{invalid_count} rows have a missing age or an age outside 18 to 100"
    )
# step 2: charges make sense
# --
def test_monthly_charges_are_positive(raw):
    charges = raw["monthly_charges"]
    valid_charges = (charges.is_finite() & (charges > 0)).fill_null(False)
    invalid_count = (~valid_charges).sum()
    assert invalid_count == 0, (
        f"{invalid_count} rows have a missing or invalid monthly charge"
    )
# step 3: category columns only contain the labels you expect (try @pytest.mark.parametrize)
# --
@pytest.mark.parametrize(
    "column, allowed_labels",
    [
        ("contract_type", ["Month-to-month", "One year", "Two year"]),
        (
            "payment_method",
            ["Electronic check", "Mailed check", "Bank transfer", "Credit card"],
        ),
    ],
)
def test_category_labels(raw, column, allowed_labels):
    labels = raw[column]
    valid_labels = labels.is_in(allowed_labels).fill_null(False)
    unexpected_labels = labels.filter(~valid_labels)
    invalid_count = len(unexpected_labels)

    assert invalid_count == 0, (
        f"{invalid_count} rows in {column} have unexpected labels "
        f"{unexpected_labels.unique().to_list()}"
    )
# step 4: your own idea
# --
def test_total_charges_are_valid(raw):
    totals = raw["total_charges"]
    valid_totals = (totals.is_finite() & (totals >= 0)).fill_null(False)
    invalid_count = (~valid_totals).sum()

    assert invalid_count == 0, (
        f"{invalid_count} rows have a missing or invalid total charge"
    )