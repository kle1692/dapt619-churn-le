import polars as pl
import pytest

from cleaning import clean


@pytest.fixture
def tiny():
    return pl.DataFrame({
        "customer_id": ["A", "A", "B", "C"],
        "age": [34, 34, 0, 55],
        "tenure_months": [6, 6, 0, 10],
        "contract_type": ["month-to-month", "month-to-month", "One year", "Two year"],
        "payment_method": ["Electronic check ", "Electronic check ", "Mailed check", "Credit card"],
        "monthly_charges": [50.0, 50.0, -24.0, 70.0],
        "total_charges": [300.0, 300.0, None, None],
        "churn": [1, 1, 0, 0],
    })


def test_clean_removes_duplicate_customers(tiny):
    cleaned = clean(tiny)
    assert cleaned["customer_id"].to_list() == ["A", "B", "C"]

def test_clean_marks_invalid_numbers_as_missing(tiny):
    cleaned = clean(tiny)

    assert cleaned["age"].to_list() == [34, None, 55]
    assert cleaned["monthly_charges"].to_list() == [50.0, None, 70.0]
    
def test_clean_standardizes_category_labels(tiny):
    cleaned = clean(tiny)

    assert cleaned["contract_type"].to_list() == ["Month-to-month", "One year", "Two year"]
    assert cleaned["payment_method"].to_list() == [
        "Electronic check",
        "Mailed check",
        "Credit card",
    ]
    
def test_clean_fills_missing_total_only_at_zero_tenure(tiny):
    cleaned = clean(tiny)
    assert cleaned["total_charges"].to_list() == [300.0, 0.0, None]
    
def test_clean_preserves_input(tiny):
    original = tiny.clone()
    clean(tiny)
    assert tiny.equals(original)