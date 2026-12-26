import joblib


# ============================================================
# 1. LOAD SAVED MODEL
# ============================================================

model_path = "models/tax_bifurcation_model.joblib"

model_package = joblib.load(model_path)

model = model_package["model"]
vectorizer = model_package["vectorizer"]

print("=" * 60)
print("        TAX TRANSACTION PREDICTION AGENT")
print("=" * 60)
print()

print("Saved model loaded successfully!")
print()


# ============================================================
# 2. PREDICTION FUNCTION
# ============================================================

def predict_tax_category(transaction_text):

    # Convert input text into TF-IDF features
    transaction_tfidf = vectorizer.transform(
        [transaction_text]
    )

    # Predict tax category
    prediction = model.predict(
        transaction_tfidf
    )[0]

    # Calculate prediction probabilities
    probabilities = model.predict_proba(
        transaction_tfidf
    )

    # Get highest probability as confidence
    confidence = probabilities.max()

    return prediction, confidence


# ============================================================
# 3. TEST THE PREDICTION AGENT
# ============================================================

if __name__ == "__main__":

    transaction = input(
        "Enter a transaction description: "
    )

    prediction, confidence = predict_tax_category(
        transaction
    )

    print()
    print("=" * 60)
    print("PREDICTION RESULT")
    print("=" * 60)
    print()

    print("Transaction:", transaction)
    print("Predicted Tax Category:", prediction)
    print(
        "Confidence:",
        round(confidence * 100, 2),
        "%"
    )

    print()
    print("Prediction completed successfully!")