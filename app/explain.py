from typing import Dict, List, Optional
from PIL import Image, ImageDraw
import io
import os


def save_heatmap(image_bytes: bytes, tokens: List[Dict], out_dir: str = "artifacts") -> Optional[str]:
    try:
        os.makedirs(out_dir, exist_ok=True)
        img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        overlay = Image.new("RGBA", img.size, (255, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        for t in tokens:
            left, top, width, height = t["bbox"]
            conf = max(0.0, min(1.0, (t.get("confidence", 0.0) / 100.0)))
            alpha = int(conf * 120)
            draw.rectangle(
                [left, top, left + width, top + height],
                fill=(255, 0, 0, alpha),
                outline=(255, 0, 0, min(255, alpha + 60)),
                width=1,
            )
        blended = Image.alpha_composite(img, overlay)
        out_path = os.path.join(out_dir, "heatmap.png")
        blended.convert("RGB").save(out_path)
        return out_path
    except Exception:
        return None


def important_words_from_evidence(fields_debug: List[Dict]) -> List[str]:
    words: List[str] = []
    for f in fields_debug:
        ev = f.get("evidence_tokens", [])
        words.extend(ev)
    # Deduplicate, keep order
    seen = set()
    ordered = []
    for w in words:
        if w not in seen:
            seen.add(w)
            ordered.append(w)
    return ordered[:30]



