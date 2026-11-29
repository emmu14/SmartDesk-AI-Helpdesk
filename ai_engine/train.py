import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score

MODEL_PATH = (
    Path(__file__).resolve().parent
    / "models"
    / "ticket_model.pkl"
)

MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)



# Load dataset
DATASET_PATH = (
    Path(__file__).resolve().parent
    / "dataset"
    / "tickets.csv"
)

data = pd.read_csv(DATASET_PATH)

X = data['description']
y = data['category']

# Split training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# Create ML pipeline
model = Pipeline([
    ('tfidf', TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        max_features=5000,
        sublinear_tf=True
    )),
    ('classifier', LogisticRegression(max_iter=1000))
])

# Train model
model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, predictions))
print("\nClassification Report:")
print(classification_report(y_test, predictions))

# Save trained model
joblib.dump(model, MODEL_PATH)

print("\nModel trained and saved successfully!")