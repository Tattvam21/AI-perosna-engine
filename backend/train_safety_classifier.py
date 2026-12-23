from __future__ import annotations

import csv
from pathlib import Path
from typing import List, Tuple

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


ROOT_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT_DIR / "DATASET" / "safety.csv"
MODEL_PATH = Path(__file__).resolve().parent / "artifacts" / "safety_classifier.joblib"


def load_dataset(path: Path) -> Tuple[List[str], List[int]]:
    texts: List[str] = []
    labels: List[int] = []

    with path.open("r", encoding="utf-8") as file:
        reader = csv.reader(file)
        header = next(reader, None)
        for row in reader:
            if not row or len(row) < 2:
                continue
            text = row[0].strip()
            label = row[1].strip()
            if not text:
                continue
            texts.append(text)
            labels.append(int(label))

    if not texts:
        raise ValueError("Dataset is empty or could not be parsed.")

    return texts, labels


def train_model(texts: List[str], labels: List[int]) -> Pipeline:
    x_train, x_test, y_train, y_test = train_test_split(
        texts,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )

    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_df=0.95)),
            ("clf", LogisticRegression(max_iter=1000)),
        ]
    )

    pipeline.fit(x_train, y_train)

    predictions = pipeline.predict(x_test)
    accuracy = accuracy_score(y_test, predictions)
    report = classification_report(y_test, predictions, digits=3)

    print(f"Validation accuracy: {accuracy:.3f}")
    print(report)

    return pipeline


def main() -> None:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    texts, labels = load_dataset(DATASET_PATH)
    model = train_model(texts, labels)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print(f"Saved model to: {MODEL_PATH}")


if __name__ == "__main__":
    main()
