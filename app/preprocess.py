import re
from typing import List


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text: str) -> List[str]:
    # Lightweight tokenizer to avoid heavy spaCy dependency by default
    cleaned = re.sub(r"[^\w\$\.%/-]", " ", text)
    tokens = [t for t in cleaned.split() if t]
    return tokens


def preprocess_text(text: str) -> str:
    text = text.replace("\x0c", " ")
    text = normalize_whitespace(text)
    return text



