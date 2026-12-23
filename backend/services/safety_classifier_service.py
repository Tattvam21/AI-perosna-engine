from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import joblib


MODEL_PATH = (
    Path(__file__).resolve().parent.parent / "artifacts" / "safety_classifier.joblib"
)

_model = None


@dataclass(frozen=True)
class SafetyDecision:
    label: int
    safe: bool
    probabilities: Dict[int, float]


def load_safety_classifier():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Safety classifier model not found. "
                "Run: python backend/train_safety_classifier.py"
            )
        _model = joblib.load(MODEL_PATH)
    return _model


def _unsafe_labels() -> List[int]:
    # Dataset labels: 0 safe, 1 safety education/neutral, 2-5 unsafe
    return [2, 3, 4, 5]


def classify_safety(text: str) -> SafetyDecision:
    model = load_safety_classifier()

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba([text])[0]
        classes = list(getattr(model, "classes_", range(len(probabilities))))
        prob_map = {
            int(label): float(prob)
            for label, prob in zip(classes, probabilities)
        }
        best_index = max(range(len(probabilities)), key=lambda i: probabilities[i])
        label = int(classes[best_index])
    else:
        label = int(model.predict([text])[0])
        prob_map = {label: 1.0}

    safe = label not in _unsafe_labels()
    return SafetyDecision(label=label, safe=safe, probabilities=prob_map)
