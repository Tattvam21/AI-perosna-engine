from services.safety_classifier_service import classify_safety


def is_safe(text: str) -> bool:
    return classify_safety(text).safe
