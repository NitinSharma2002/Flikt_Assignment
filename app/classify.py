from typing import List, Tuple
import os


_LABELS = ["invoice", "resume", "report"]


def zero_shot_labels() -> List[str]:
    return list(_LABELS)


def classify_document(text: str) -> Tuple[str, float, List[Tuple[str, float]]]:
    """Heuristic + optional zero-shot classification.

    If TRANSFORMERS_DISABLE is set, fall back to simple keyword heuristics.
    Otherwise use a zero-shot pipeline for better results.
    """
    if os.getenv("TRANSFORMERS_DISABLE", "0") == "1":
        return _heuristic_classify(text)
    try:
        from transformers import pipeline

        clf = pipeline(
            "zero-shot-classification",
            model=os.getenv("ZSL_MODEL", "valhalla/distilbart-mnli-12-1"),
        )
        result = clf(text, _LABELS)
        scores = list(zip(result["labels"], result["scores"]))
        top_label = result["labels"][0]
        top_score = float(result["scores"][0])
        return top_label, top_score, scores
    except Exception:
        return _heuristic_classify(text)


def _heuristic_classify(text: str) -> Tuple[str, float, List[Tuple[str, float]]]:
    lowered = text.lower()
    hints = {
        "invoice": ["invoice", "qty", "subtotal", "gst", "total", "vendor"],
        "resume": ["experience", "skills", "education", "curriculum vitae", "profile"],
        "report": ["introduction", "abstract", "conclusion", "methodology", "findings"],
    }
    scores = []
    for label in _LABELS:
        score = sum(1 for h in hints[label] if h in lowered) / (len(hints[label]) + 1e-6)
        scores.append((label, score))
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[0][0], scores[0][1], scores



