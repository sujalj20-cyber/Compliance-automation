import pandas as pd
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import hstack
from scipy.sparse import csr_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report


training_file = "data/tax_training_7000.csv"
test_file = "data/tax_unseen_test.csv"


training_data = pd.read_csv(training_file)
test_data = pd.read_csv(test_file)


print("Unseen Test Agent Started!")
print()

print("Training records:", len(training_data))
print("Unseen test records:", len(test_data))
print()


X_train = training_data["Particulars"]
y_train = training_data["Tax Category"]

X_test = test_data["Particulars"]
y_test = test_data["Tax Category"]

def create_tax_features(text_data):

    features = []

    for text in text_data:

        text = text.lower()

        features.append([
            int("80tta" in text or "80 tta" in text),
            int("80c" in text or "80 c" in text),
            int("80d" in text or "80 d" in text),
            int("80g" in text or "80 g" in text),
            int("tds" in text),
            int("hra" in text),
            int("lic" in text or "life insurance" in text),
            int("ppf" in text or "provident fund" in text),
            int("salary" in text or "employee" in text),
            int("rent" in text or "rental" in text),
            int("capital gain" in text or "shares" in text or "stocks" in text),
            int("fixed deposit" in text or "fd interest" in text),
            int("savings account" in text or "savings bank" in text),
            int("advance tax" in text or "tax paid" in text),
            int("professional" in text or "consultancy" in text or "freelance" in text)
        ])

    return np.array(features)


word_vectorizer = TfidfVectorizer(
    lowercase=True,
    stop_words="english",
    ngram_range=(1, 2),
    sublinear_tf=True
)

char_vectorizer = TfidfVectorizer(
    analyzer="char",
    ngram_range=(3, 5),
    min_df=2,
    sublinear_tf=True
)


X_train_word = word_vectorizer.fit_transform(X_train)

X_test_word = word_vectorizer.transform(X_test)


X_train_char = char_vectorizer.fit_transform(X_train)

X_test_char = char_vectorizer.transform(X_test)


X_train_domain = create_tax_features(X_train)

X_test_domain = create_tax_features(X_test)


X_train_domain = csr_matrix(X_train_domain)

X_test_domain = csr_matrix(X_test_domain)


X_train_tfidf = hstack([
    X_train_word,
    X_train_char,
    X_train_domain
])

X_test_tfidf = hstack([
    X_test_word,
    X_test_char,
    X_test_domain
])

print("NLP and tax-domain feature extraction completed!")
print()

print("Word TF-IDF features:", X_train_word.shape[1])
print("Character TF-IDF features:", X_train_char.shape[1])
print("Tax-domain features:", X_train_domain.shape[1])

print()

print("Final training feature shape:", X_train_tfidf.shape)
print("Final testing feature shape:", X_test_tfidf.shape)

print()

char_vectorizer = TfidfVectorizer(
    analyzer="char",
    ngram_range=(3, 5),
    min_df=2,
    sublinear_tf=True
)


X_train_word = word_vectorizer.fit_transform(X_train)
X_test_word = word_vectorizer.transform(X_test)


X_train_char = char_vectorizer.fit_transform(X_train)
X_test_char = char_vectorizer.transform(X_test)


X_train_tfidf = hstack([
    X_train_word,
    X_train_char
])

X_test_tfidf = hstack([
    X_test_word,
    X_test_char
])


print("TF-IDF processing completed!")
print()

print("Training TF-IDF shape:", X_train_tfidf.shape)
print("Unseen test TF-IDF shape:", X_test_tfidf.shape)
print()


model = LogisticRegression(
    max_iter=1000
)


model.fit(X_train_tfidf, y_train)


print("Model trained on", len(training_data), "records!")
print()


predictions = model.predict(X_test_tfidf)

probabilities = model.predict_proba(X_test_tfidf)

confidence_scores = probabilities.max(axis=1)


accuracy = accuracy_score(
    y_test,
    predictions
)


results = pd.DataFrame({
    "Particulars": X_test.values,
    "Actual": y_test.values,
    "Predicted": predictions,
    "Confidence": confidence_scores
})


results["Confidence"] = (
    results["Confidence"] * 100
).round(2)


results["Correct"] = (
    results["Actual"] == results["Predicted"]
)


print("Unseen Test Accuracy:", accuracy)

print()

print("Unseen Test Results:")
print(
    results.to_string(index=False)
)

print()

print("Classification Report:")
print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)

print()

print("Correct predictions:",
      results["Correct"].sum())

print("Incorrect predictions:",
      (~results["Correct"]).sum())

print()
print("Incorrect Predictions:")
print()

incorrect_results = results[
    results["Correct"] == False
]

print(
    incorrect_results.to_string(index=False)
)