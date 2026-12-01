"""Part 3: compare three models with 3-fold cross-validated AUC. Run from the repo root:  python src/train.py"""
import time

import joblib
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from tabicl import TabICLClassifier  # if tabicl won't install, see the Google Colab note in Part 3
from cleaning import clean, load_raw
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 314

df = clean(load_raw())

# step 1: build the features X (a pandas DataFrame of numbers) and the target y
#         hint: drop customer_id and churn, one-hot encode the text columns with .to_dummies(),
#         then .to_pandas(); models can't use missing values, so handle any that are left
# --
X = df.drop(
    "customer_id", "churn", "cancellation_reason", "total_charges"
).to_pandas()

y = df["churn"].to_pandas()

print("Input table shape:", X.shape)
print("Churn outcome shape:", y.shape)
# step 2: set up 3-fold stratified cross-validation with shuffle=True and random_state=SEED
# --
cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
print("Cross-validation folds:", cv.get_n_splits())
# step 3: for each of the three models, run cross_val_score(..., scoring="roc_auc"),
#         and print the mean and standard deviation of the AUC and how long it took
# --
numeric_columns = ["age", "tenure_months", "monthly_charges"]
text_columns = [column for column in X.columns if column not in numeric_columns]

numeric_steps = make_pipeline(
    SimpleImputer(strategy="median"),
    StandardScaler(),
)

preprocessor = ColumnTransformer([
    ("numeric", numeric_steps, numeric_columns),
    ("text", OneHotEncoder(handle_unknown="ignore", sparse_output=False), text_columns),
])

models = {
    "Logistic regression": LogisticRegression(max_iter=1000, random_state=SEED),
    "Gradient boosting": HistGradientBoostingClassifier(random_state=SEED),
    "TabICL": TabICLClassifier(random_state=SEED),
}

for name, estimator in models.items():
    print(f"Evaluating {name}...")
    pipeline = make_pipeline(preprocessor, estimator)

    start = time.perf_counter()
    scores = cross_val_score(
        pipeline, X, y, cv=cv, scoring="roc_auc", error_score="raise"
    )
    elapsed = time.perf_counter() - start

    print(f"{name} | AUC {scores.mean():.4f} ± {scores.std():.4f} | {elapsed:.2f} seconds")
# step 4: fit the model you picked on all of X and y, and save it together with its feature columns,
#         so the app can line up a new customer's columns with the ones the model was trained on:
#         joblib.dump({"model": model, "columns": list(X.columns)}, "models/churn_model.joblib")
# --
final_model = make_pipeline(preprocessor, models["Logistic regression"])
final_model.fit(X, y)

model_path = "models/churn_model.joblib"
joblib.dump(
    {"model": final_model, "columns": list(X.columns)},
    model_path,
)

print(f"Saved model to {model_path}")