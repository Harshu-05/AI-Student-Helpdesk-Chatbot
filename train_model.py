
import json
import joblib
from pathlib import Path
from collections import Counter

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    GridSearchCV
)
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "intents_merged_preview.json"
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_FILE = MODEL_DIR / "intent_model.joblib"


# Load dataset
with open(DATA_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

texts = []
labels = []

for intent in data["intents"]:
    for pattern in intent["patterns"]:
        if pattern.strip():
            texts.append(pattern.strip())
            labels.append(intent["tag"])


# Dataset summary
counts = Counter(labels)

print("\nDataset summary:")
for tag, count in sorted(counts.items()):
    print(f"{tag}: {count}")

# Make sure every category has enough samples
if min(counts.values()) < 3:
    raise ValueError(
        "Each intent needs at least 3 examples for this evaluation."
    )


# Split data before model selection
X_train, X_test, y_train, y_test = train_test_split(
    texts,
    labels,
    test_size=0.20,
    random_state=42,
    stratify=labels
)


# Build pipeline
pipeline = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            strip_accents="unicode",
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        LinearSVC(
            class_weight="balanced",
            random_state=42
        )
    )
])


# Hyperparameter search
parameters = {
    "tfidf__ngram_range": [(1, 1), (1, 2), (1, 3)],
    "tfidf__min_df": [1, 2],
    "tfidf__max_df": [0.95, 1.0],
    "classifier__C": [0.1, 0.5, 1, 2, 5, 10]
}

cv = StratifiedKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

search = GridSearchCV(
    estimator=pipeline,
    param_grid=parameters,
    scoring="accuracy",
    cv=cv,
    n_jobs=-1,
    verbose=1
)

print("\nSearching for the best model...")
search.fit(X_train, y_train)

best_model = search.best_estimator_

print("\nBest parameters:")
print(search.best_params_)

print(
    "Cross-validation accuracy:",
    round(search.best_score_, 4)
)


# Evaluate on untouched holdout set
predictions = best_model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

# Show facilities classification errors
print("\nFacilities Misclassification Analysis")
print("-------------------------------------")

for question, actual, predicted in zip(X_test, y_test, predictions):
    if actual == "facilities":
        status = "CORRECT" if actual == predicted else "WRONG"
        print(f"\nQuestion: {question}")
        print(f"Actual intent: {actual}")
        print(f"Predicted intent: {predicted}")
        print(f"Status: {status}")

print("\nFinal Holdout Evaluation")
print("------------------------")
print("Holdout accuracy:", round(accuracy, 4))

print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)

# Confusion matrix
print("\nConfusion Matrix")
print("----------------")

cm = confusion_matrix(
    y_test,
    predictions,
    labels=best_model.classes_
)

print(cm)

# Display confusion matrix
disp = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=best_model.classes_
)

disp.plot(xticks_rotation=45)
import matplotlib.pyplot as plt
plt.tight_layout()
plt.show()


# Save model
joblib.dump(best_model, MODEL_FILE)

print("\nBest model saved successfully!")
print("Location:", MODEL_FILE)
