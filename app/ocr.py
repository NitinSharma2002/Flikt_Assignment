from typing import Dict, List, Tuple
from PIL import Image
import io
import pytesseract


def run_tesseract_ocr(image_bytes: bytes) -> Tuple[str, List[Dict]]:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
    tokens: List[Dict] = []
    words: List[str] = []
    n = len(data.get("text", []))
    for i in range(n):
        word = data["text"][i]
        conf = float(data["conf"][i]) if str(data["conf"][i]).strip() != "-1" else 0.0
        if not word:
            continue
        bbox = (data["left"][i], data["top"][i], data["width"][i], data["height"][i])
        tokens.append({"word": word, "confidence": conf, "bbox": bbox})
        words.append(word)
    return " ".join(words), tokens


def ocr(image_bytes: bytes) -> Tuple[str, List[Dict]]:
    # For simplicity use Tesseract by default (installed by pytesseract expects system binary)
    return run_tesseract_ocr(image_bytes)



