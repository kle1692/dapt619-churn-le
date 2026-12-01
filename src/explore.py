"""Part 2: what drives churn? Run from the repo root:  python src/explore.py"""
import polars as pl
from cleaning import clean, load_raw

df = clean(load_raw())

# step 1: churn rate by contract type (number of customers and churn rate per contract type)
# --
churn_by_contract = (
    df.group_by("contract_type")
    .agg(
        pl.len().alias("customers"),
        pl.col("churn").sum().alias("churned"),
        (pl.col("churn").mean() * 100).round(1).alias("churn_rate_pct"),
    )
    .sort("contract_type")
)

print(churn_by_contract)
# step 2: your own question for the retention team (combining two columns is a good idea)
# -- Among month-to-month customers, how does churn differ between customers with 0–6 months of tenure and those with 7 months or more? Tenure means how long someone has been a customer.
month_to_month = df.filter(pl.col("contract_type") == "Month-to-month")

churn_by_tenure = (
    month_to_month.with_columns(
        pl.when(pl.col("tenure_months") <= 6)
        .then(pl.lit("0–6 months"))
        .otherwise(pl.lit("7+ months"))
        .alias("tenure_group")
    )
    .group_by("tenure_group")
    .agg(
        pl.len().alias("customers"),
        pl.col("churn").sum().alias("churned"),
        (pl.col("churn").mean() * 100).round(1).alias("churn_rate_pct"),
    )
    .sort("tenure_group")
)

print(churn_by_tenure)
# step 3: one of your queries as a lazy query: start from pl.scan_csv("data/raw/churn_raw.csv"),
#         then print(q.explain())
# --
lazy_churn_by_contract = (
    clean(pl.scan_csv("data/raw/churn_raw.csv"))
    .group_by("contract_type")
    .agg(
        pl.len().alias("customers"),
        pl.col("churn").sum().alias("churned"),
        (pl.col("churn").mean() * 100).round(1).alias("churn_rate_pct"),
    )
    .sort("contract_type")
)

print("\nLazy query plan")
print(lazy_churn_by_contract.explain())

print("\nLazy query results")
print(lazy_churn_by_contract.collect())