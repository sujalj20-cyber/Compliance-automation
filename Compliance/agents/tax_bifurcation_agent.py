import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


# ============================================================
# 1. LOAD TRAINING DATA
# ============================================================

file_path = "data/tax_training_7000.csv"

data = pd.read_csv(file_path)

print("=" * 60)
print("        TAX BIFURCATION AGENT")
print("=" * 60)
print()

print("Training dataset loaded successfully!")
print("Total records:", len(data))
print("Total categories:", data["Tax Category"].nunique())
print()


# ============================================================
# 2. DISPLAY DATASET INFORMATION
# ============================================================

print("Dataset columns:")
print(data.columns.tolist())
print()

print("Missing Particulars:", data["Particulars"].isna().sum())
print("Missing Tax Category:", data["Tax Category"].isna().sum())
print()

print("Records per category:")
print(data["Tax Category"].value_counts())
print()


# ============================================================
# 3. DEFINE INPUT AND TARGET
# ============================================================

X = data["Particulars"]
y = data["Tax Category"]


# ============================================================
# 4. SPLIT DATA INTO TRAINING AND TESTING
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Data split completed!")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print()


# ============================================================
# 5. TEXT FEATURE EXTRACTION USING TF-IDF
# ============================================================

vectorizer = TfidfVectorizer(
    lowercase=True,
    stop_words="english"
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

print("TF-IDF processing completed!")
print("Training TF-IDF shape:", X_train_tfidf.shape)
print("Testing TF-IDF shape:", X_test_tfidf.shape)
print()


# ============================================================
# 6. TRAIN LOGISTIC REGRESSION MODEL
# ============================================================

model = LogisticRegression(
    max_iter=1000
)

model.fit(X_train_tfidf, y_train)

print("Machine Learning model trained successfully!")
print()


# ============================================================
# 7. MAKE PREDICTIONS
# ============================================================

predictions = model.predict(X_test_tfidf)

probabilities = model.predict_proba(X_test_tfidf)

confidence_scores = probabilities.max(axis=1)


# ============================================================
# 8. CALCULATE MODEL ACCURACY
# ============================================================

accuracy = accuracy_score(
    y_test,
    predictions
)

print("=" * 60)
print("MODEL PERFORMANCE")
print("=" * 60)

print()
print("Model Accuracy:", round(accuracy * 100, 2), "%")
print()


# ============================================================
# 9. CONFUSION MATRIX
# ============================================================

cm = confusion_matrix(
    y_test,
    predictions,
    labels=model.classes_
)

print("Confusion Matrix:")
print(cm)
print()


# ============================================================
# 10. PREDICTION RESULTS WITH CONFIDENCE
# ============================================================

results = pd.DataFrame({
    "Actual": y_test.values,
    "Predicted": predictions,
    "Confidence": confidence_scores
})

results["Confidence"] = (
    results["Confidence"] * 100
).round(2)

print("=" * 60)
print("PREDICTION RESULTS")
print("=" * 60)
print()

print(results.to_string(index=False))
print()


# ============================================================
# 11. CLASSIFICATION REPORT
# ============================================================

print("=" * 60)
print("CLASSIFICATION REPORT")
print("=" * 60)
print()

print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)


# ============================================================
# 12. SAVE MODEL AND TF-IDF VECTORIZER
# ============================================================

os.makedirs(
    "models",
    exist_ok=True
)

model_package = {
    "model": model,
    "vectorizer": vectorizer
}

model_path = "models/tax_bifurcation_model.joblib"

joblib.dump(
    model_package,
    model_path
)

print("=" * 60)
print("MODEL SAVING")
print("=" * 60)
print()

print("Model and vectorizer saved successfully!")
print("Saved to:", model_path)
print()


# ============================================================
# 13. DISPLAY MODEL INFORMATION
# ============================================================

print("=" * 60)
print("FINAL MODEL INFORMATION")
print("=" * 60)
print()

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Number of categories:", len(model.classes_))
print("Number of TF-IDF features:", X_train_tfidf.shape[1])
print("Model:", "Logistic Regression")
print("Vectorizer:", "Word-level TF-IDF")
print("Accuracy:", round(accuracy * 100, 2), "%")
print()

print("Tax Bifurcation Agent completed successfully!")