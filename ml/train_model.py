import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

from xgboost import XGBClassifier


# ==========================================
# 1. LOAD DATASET
# ==========================================

data = pd.read_csv(
    "ml/dataset/revenue_recovery_dataset_20000.csv"
)

print("Dataset loaded successfully!")
print("Rows:", data.shape[0])
print("Columns:", data.shape[1])


# ==========================================
# 2. SEPARATE FEATURES AND TARGET
# ==========================================

# Target column
y = data["recovered"]

# Remove columns that should NOT be used for prediction
X = data.drop(
    columns=[
        "payment_id",
        "recovered",
        "recovered_amount"
    ]
)

print("\nFeatures used for training:")
print(X.columns.tolist())


# ==========================================
# 3. IDENTIFY CATEGORICAL FEATURES
# ==========================================

categorical_features = [
    "payment_method",
    "failure_reason",
    "customer_value"
]

numeric_features = [
    column
    for column in X.columns
    if column not in categorical_features
]


# ==========================================
# 4. PREPROCESSING
# ==========================================

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),

        (
            "numeric",
            "passthrough",
            numeric_features
        )
    ]
)


# ==========================================
# 5. XGBOOST MODEL
# ==========================================

xgb_model = XGBClassifier(
    n_estimators=350,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.85,
    colsample_bytree=0.85,

    objective="binary:logistic",

    eval_metric="logloss",

    random_state=42,

    n_jobs=4
)


# ==========================================
# 6. CREATE PIPELINE
# ==========================================

pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", xgb_model)
    ]
)


# ==========================================
# 7. TRAIN / TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,

    test_size=0.20,

    stratify=y,

    random_state=42
)


print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))


# ==========================================
# 8. TRAIN MODEL
# ==========================================

print("\nTraining XGBoost model...")

pipeline.fit(
    X_train,
    y_train
)

print("Model training completed!")


# ==========================================
# 9. MAKE PREDICTIONS
# ==========================================

predictions = pipeline.predict(X_test)

probabilities = pipeline.predict_proba(
    X_test
)[:, 1]


# ==========================================
# 10. MODEL EVALUATION
# ==========================================

accuracy = accuracy_score(
    y_test,
    predictions
)

precision = precision_score(
    y_test,
    predictions
)

recall = recall_score(
    y_test,
    predictions
)

f1 = f1_score(
    y_test,
    predictions
)

roc_auc = roc_auc_score(
    y_test,
    probabilities
)


print("\n================================")
print("MODEL PERFORMANCE")
print("================================")

print(f"Accuracy  : {accuracy:.4f}")
print(f"Precision : {precision:.4f}")
print(f"Recall    : {recall:.4f}")
print(f"F1 Score  : {f1:.4f}")
print(f"ROC-AUC   : {roc_auc:.4f}")


# ==========================================
# 11. SAVE MODEL
# ==========================================

model_path = "ml/recovery_model.joblib"

joblib.dump(
    pipeline,
    model_path
)

print("\n================================")
print("MODEL SAVED")
print("================================")

print("Location:", model_path)