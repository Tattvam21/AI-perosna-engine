from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict

import joblib


MODEL_PATH = (
    Path(__file__).resolve().parent.parent / "artifacts" / "memory_classifier.joblib"
)

_model = None


@dataclass(frozen=True)
class MemoryDecision:
    label: int
    store: bool
    priority: str
    probabilities: Dict[int, float]


def load_classifier():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Memory classifier model not found. "
                "Run: python backend/train_memory_classifier.py"
            )
        _model = joblib.load(MODEL_PATH)
    return _model


def classify_memory(text: str) -> MemoryDecision:
    model = load_classifier()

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

    store = label in (2, 3)
    priority = "high" if label == 3 else "normal"

    return MemoryDecision(
        label=label,
        store=store,
        priority=priority,
        probabilities=prob_map,
    )
