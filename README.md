# Customer churn: <Khanh Le>

DAPT 619 · Fall 2026 homework. Instructions: `class-material/HW_instructions.md` in the course repo.

## How to run

Use Python 3.12 and Git Bash on Windows. Run each command separately.

```bash
git clone https://github.com/kle1692/dapt619-churn-le.git
cd dapt619-churn-le
py -3.12 -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m pytest -v
python src/app.py
```

The full test run should show **6 failed, 6 passed**. The six expected failures flag duplicate IDs, invalid ages, invalid monthly charges, unexpected contract labels, unexpected payment labels, and missing total charges in the raw CSV. All five cleaning tests should pass.
The full test run should show **6 failed, 6 passed**. The six expected failures flag duplicate IDs, invalid ages, invalid monthly charges, unexpected contract labels, unexpected payment labels, and missing total charges in the raw CSV. All five cleaning tests should pass.

## 1. Data issues

| # | Problem | Rows affected | How you found it | What you did about it, and why |
|---|---|---:|---|---|
| 1 | Duplicate customer records | 40 flagged, including 20 extra copies | The file has 3,020 rows, 3,000 unique customer IDs, and 3,000 distinct full rows. | Keep one copy of each record so every customer is counted once. |
| 2 | Age is missing or outside 18–100 | 35 | The age-range test flagged these rows. | Mark invalid ages as missing so the customer records can still be used. Fill missing ages with the median age from the training data during modeling. |
| 3 | Monthly charge is missing or invalid | 4 | The monthly-charge test checked for a valid number greater than zero. | Mark invalid charges as missing because the correct amounts are unknown. Fill them with the median monthly charge from the training data during modeling. |
| 4 | Lowercase `month-to-month` label | 40 | The contract label test flagged the lowercase spelling. | Change it to `Month-to-month` so all customers on the same contract are grouped together. |
| 5 | Extra space after `Electronic check` | 31 | The payment label test showed a trailing space. | Trim the space so both spellings count as the same payment method. |
| 6 | Missing total charges | 42 | The total-charge test flagged these rows. A follow-up check showed that all 42 had zero months of tenure. | Fill missing totals with `$0` only when tenure is zero, assuming those customers have accrued no charges. |

Final `pytest -v` output:

```
================================================================= test session starts =================================================================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\khanh\Desktop\MDA\Fall 2026\DAPT619-Analytics Computing III\dapt619-churn-le\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\khanh\Desktop\MDA\Fall 2026\DAPT619-Analytics Computing III\dapt619-churn-le
configfile: pyproject.toml
plugins: anyio-4.16.0
collected 12 items                                                                                                                                     

tests/test_cleaning.py::test_clean_removes_duplicate_customers PASSED                                                                            [  8%]
tests/test_cleaning.py::test_clean_marks_invalid_numbers_as_missing PASSED                                                                       [ 16%]
tests/test_cleaning.py::test_clean_standardizes_category_labels PASSED                                                                           [ 25%]
tests/test_cleaning.py::test_clean_fills_missing_total_only_at_zero_tenure PASSED                                                                [ 33%]
tests/test_cleaning.py::test_clean_preserves_input PASSED                                                                                        [ 41%]
tests/test_raw_data.py::test_churn_is_binary PASSED                                                                                              [ 50%]
tests/test_raw_data.py::test_customer_id_unique FAILED                                                                                           [ 58%]
tests/test_raw_data.py::test_age_is_in_valid_range FAILED                                                                                        [ 66%]
tests/test_raw_data.py::test_monthly_charges_are_positive FAILED                                                                                 [ 75%]
tests/test_raw_data.py::test_category_labels[contract_type-allowed_labels0] FAILED                                                               [ 83%]
tests/test_raw_data.py::test_category_labels[payment_method-allowed_labels1] FAILED                                                              [ 91%]
tests/test_raw_data.py::test_total_charges_are_valid FAILED                                                                                      [100%]

====================================================================== FAILURES =======================================================================
_______________________________________________________________ test_customer_id_unique _______________________________________________________________

raw = shape: (3_020, 15)
┌─────────────┬─────┬────────┬───────────────┬───┬─────────────────┬───────────────┬───────────────...   │
└─────────────┴─────┴────────┴───────────────┴───┴─────────────────┴───────────────┴─────────────────────┴───────┘

    def test_customer_id_unique(raw):
        n = raw["customer_id"].is_duplicated().sum()
>       assert n == 0, f"{n} rows share a customer_id"
E       AssertionError: 40 rows share a customer_id
E       assert 40 == 0

tests\test_raw_data.py:19: AssertionError
_____________________________________________________________ test_age_is_in_valid_range ______________________________________________________________

raw = shape: (3_020, 15)
┌─────────────┬─────┬────────┬───────────────┬───┬─────────────────┬───────────────┬───────────────...   │
└─────────────┴─────┴────────┴───────────────┴───┴─────────────────┴───────────────┴─────────────────────┴───────┘

    def test_age_is_in_valid_range(raw):
        ages = raw["age"]
        valid_ages = ages.is_between(18, 100).fill_null(False)
        invalid_count = (~valid_ages).sum()
>       assert invalid_count == 0, (
            f"{invalid_count} rows have a missing age or an age outside 18 to 100"
        )
E       AssertionError: 35 rows have a missing age or an age outside 18 to 100
E       assert 35 == 0

tests\test_raw_data.py:28: AssertionError
__________________________________________________________ test_monthly_charges_are_positive __________________________________________________________

raw = shape: (3_020, 15)
┌─────────────┬─────┬────────┬───────────────┬───┬─────────────────┬───────────────┬───────────────...   │
└─────────────┴─────┴────────┴───────────────┴───┴─────────────────┴───────────────┴─────────────────────┴───────┘

    def test_monthly_charges_are_positive(raw):
        charges = raw["monthly_charges"]
        valid_charges = (charges.is_finite() & (charges > 0)).fill_null(False)
        invalid_count = (~valid_charges).sum()
>       assert invalid_count == 0, (
            f"{invalid_count} rows have a missing or invalid monthly charge"
        )
E       AssertionError: 4 rows have a missing or invalid monthly charge
E       assert 4 == 0

tests\test_raw_data.py:37: AssertionError
_________________________________________________ test_category_labels[contract_type-allowed_labels0] _________________________________________________

raw = shape: (3_020, 15)
┌─────────────┬─────┬────────┬───────────────┬───┬─────────────────┬───────────────┬───────────────...   │
└─────────────┴─────┴────────┴───────────────┴───┴─────────────────┴───────────────┴─────────────────────┴───────┘
column = 'contract_type', allowed_labels = ['Month-to-month', 'One year', 'Two year']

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
    
>       assert invalid_count == 0, (
            f"{invalid_count} rows in {column} have unexpected labels "
            f"{unexpected_labels.unique().to_list()}"
        )
E       AssertionError: 40 rows in contract_type have unexpected labels ['month-to-month']
E       assert 40 == 0

tests\test_raw_data.py:58: AssertionError
________________________________________________ test_category_labels[payment_method-allowed_labels1] _________________________________________________

raw = shape: (3_020, 15)
┌─────────────┬─────┬────────┬───────────────┬───┬─────────────────┬───────────────┬───────────────...   │
└─────────────┴─────┴────────┴───────────────┴───┴─────────────────┴───────────────┴─────────────────────┴───────┘
column = 'payment_method', allowed_labels = ['Electronic check', 'Mailed check', 'Bank transfer', 'Credit card']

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
    
>       assert invalid_count == 0, (
            f"{invalid_count} rows in {column} have unexpected labels "
            f"{unexpected_labels.unique().to_list()}"
        )
E       AssertionError: 31 rows in payment_method have unexpected labels ['Electronic check ']
E       assert 31 == 0

tests\test_raw_data.py:58: AssertionError
____________________________________________________________ test_total_charges_are_valid _____________________________________________________________

raw = shape: (3_020, 15)
┌─────────────┬─────┬────────┬───────────────┬───┬─────────────────┬───────────────┬───────────────...   │
└─────────────┴─────┴────────┴───────────────┴───┴─────────────────┴───────────────┴─────────────────────┴───────┘

    def test_total_charges_are_valid(raw):
        totals = raw["total_charges"]
        valid_totals = (totals.is_finite() & (totals >= 0)).fill_null(False)
        invalid_count = (~valid_totals).sum()
    
>       assert invalid_count == 0, (
            f"{invalid_count} rows have a missing or invalid total charge"
        )
E       AssertionError: 42 rows have a missing or invalid total charge
E       assert 42 == 0

tests\test_raw_data.py:69: AssertionError
=============================================================== short test summary info ===============================================================
FAILED tests/test_raw_data.py::test_customer_id_unique - AssertionError: 40 rows share a customer_id
FAILED tests/test_raw_data.py::test_age_is_in_valid_range - AssertionError: 35 rows have a missing age or an age outside 18 to 100
FAILED tests/test_raw_data.py::test_monthly_charges_are_positive - AssertionError: 4 rows have a missing or invalid monthly charge
FAILED tests/test_raw_data.py::test_category_labels[contract_type-allowed_labels0] - AssertionError: 40 rows in contract_type have unexpected labels ['month-to-month']
FAILED tests/test_raw_data.py::test_category_labels[payment_method-allowed_labels1] - AssertionError: 31 rows in payment_method have unexpected labels ['Electronic check ']
FAILED tests/test_raw_data.py::test_total_charges_are_valid - AssertionError: 42 rows have a missing or invalid total charge
============================================================= 6 failed, 6 passed in 0.30s =============================================================
```

## 2. What drives churn?

### Churn rate by contract type

| Contract type | Customers | Churned | Churn rate |
|---|---:|---:|---:|
| Month-to-month | 1,638 | 719 | 43.9% |
| One year | 742 | 110 | 14.8% |
| Two year | 620 | 43 | 6.9% |

Month-to-month customers had the highest observed churn rate at 43.9%.

### Among month-to-month customers, how does churn vary by tenure?

| Customer tenure | Customers | Churned | Churn rate |
|---|---:|---:|---:|
| 0–6 months | 179 | 141 | 78.8% |
| 7+ months | 1,459 | 578 | 39.6% |

The observed churn rate for customers with 0–6 months of tenure was about twice the rate for customers with 7 or more months.

### Lazy query plan

```text
SORT BY [col("contract_type")]
  AGGREGATE[maintain_order: false]
    [len().alias("customers"), col("churn").sum().alias("churned"), ((col("churn").mean() * 100.0)).round().alias("churn_rate_pct")] BY [col("contract_type")]
    FROM
     WITH_COLUMNS:
     [col("contract_type").replace([["month-to-month"], ["Month-to-month"]])]
      simple π 2/2 ["contract_type", "churn"]
        UNIQUE[maintain_order: false, keep_strategy: First] BY Some(["customer_id"])
          simple π 3/3 ["contract_type", "churn", ... 1 other column]
            Csv SCAN [data/raw/churn_raw.csv]
            PROJECT 3/15 COLUMNS
            ESTIMATED ROWS: 2482
```
What Polars optimized:

Polars used projection pushdown to load only the three columns the query needed from the CSV: `customer_id` to remove duplicates, `contract_type` to group customers, and `churn` to calculate churn rates.


## 3. Model comparison

All three models used the same three stratified validation folds with `random_state=314`. AUC measures how well a model ranks customers who churned above customers who stayed. The ± value is the standard deviation across the three folds, and the time covers fitting and scoring all three folds.

| Model | Mean AUC ± standard deviation | Total time |
|---|---:|---:|
| Logistic regression | 0.8311 ± 0.0019 | 0.09 seconds |
| Gradient boosting | 0.8038 ± 0.0093 | 0.66 seconds |
| TabICL | 0.8395 ± 0.0057 | 61.04 seconds |

I would use logistic regression for the retention app. Its mean AUC was only 0.0084 below TabICL's. Its coefficients help explain how customer details influence the prediction, and the model can run locally on a regular CPU at low cost. The team can check performance on new customer data and refit the model when performance drops.


## 4. App

### Example prediction

![The app shows a 91% churn probability for the sample customer](screenshots/prediction.png)

### Error for a negative monthly charge

![The app asks for a monthly charge greater than $0 after the user enters -25](screenshots/error.png)
