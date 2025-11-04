from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from typing import Dict, Any, List
from .ocr import ocr
from .preprocess import preprocess_text
from .classify import classify_document, zero_shot_labels
from .extract import extract_fields
from .reasoning import reason_about
from .explain import save_heatmap, important_words_from_evidence
from .schemas import InferenceResult, FieldExtraction, ReasoningDecision, Explainability


app = FastAPI(title="Flikt Intelligent Document AI", version="0.1.0")


@app.get("/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "supported_types": zero_shot_labels()}


@app.post("/infer")
async def infer(file: UploadFile = File(...)) -> JSONResponse:
    image_bytes = await file.read()

    # OCR
    raw_text, tokens = ocr(image_bytes)

    # Preprocess
    text = preprocess_text(raw_text)

    # Classify
    doc_type, doc_score, ranked = classify_document(text)

    # Extract fields
    extracted = extract_fields(doc_type, text)

    # Build debug objects
    fields_debug: List[FieldExtraction] = []
    fields_flat: Dict[str, Any] = {}
    for k, v in extracted.items():
        fields_flat[k] = v.get("value")
        fields_debug.append(
            FieldExtraction(name=k, value=v.get("value"), confidence=v.get("confidence", 0.0), evidence_tokens=v.get("evidence", []))
        )

    # Reasoning
    decision, conf, notes = reason_about(doc_type, extracted)
    reasoning = ReasoningDecision(decision=decision, confidence_score=conf, notes=notes)

    # Explainability artifacts
    heatmap_path = save_heatmap(image_bytes, tokens)
    important_words = important_words_from_evidence([f.dict() for f in fields_debug])
    explain = Explainability(important_words=important_words, heatmap_path=heatmap_path)

    result = InferenceResult(
        document_type=doc_type,
        fields_extracted=fields_flat,
        fields_debug=fields_debug,
        reasoning=reasoning,
        explainability=explain,
    )

    return JSONResponse(result.dict())


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)



