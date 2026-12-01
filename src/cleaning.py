import polars as pl


def load_raw(path="data/raw/churn_raw.csv"):
    return pl.read_csv(path)


def clean(df: pl.DataFrame) -> pl.DataFrame:
    """Return a cleaned copy of the customer data."""
    df = df.unique(subset="customer_id", keep="first", maintain_order=True)

    age = pl.col("age")
    monthly_charge = pl.col("monthly_charges")
    total_charge = pl.col("total_charges")

    valid_age = age.is_between(18, 100)
    valid_charge = monthly_charge.is_finite() & (monthly_charge > 0)
    missing_total_at_zero_tenure = total_charge.is_null() & (pl.col("tenure_months") == 0)

    return df.with_columns(
        pl.when(valid_age).then(age).otherwise(None).alias("age"),
        pl.when(valid_charge).then(monthly_charge).otherwise(None).alias("monthly_charges"),
        pl.col("contract_type").replace({"month-to-month": "Month-to-month"}),
        pl.col("payment_method").str.strip_chars(),
        pl.when(missing_total_at_zero_tenure)
        .then(0.0)
        .otherwise(total_charge)
        .alias("total_charges"),
    )