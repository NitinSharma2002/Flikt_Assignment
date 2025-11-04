# Flikt Intelligent Document AI (MVP)

End-to-end pipeline to process image-based documents (invoice, resume, report): OCR → preprocess → classify → extract → reason → explain. Exposes a FastAPI `/infer` endpoint returning structured JSON and artifacts.

## Features
- OCR via Tesseract (pytesseract)
- Lightweight preprocessing/tokenization
- Zero-shot document classification (DistilBART MNLI) with heuristic fallback
- Rule-based entity extraction per document type
- Reasoning layer for simple validations
- Explainability: evidence keywords and an overlay heatmap image

## Quickstart

1) Install system dependencies
- Windows: Install Tesseract OCR and add to PATH. Recommended installer: `https://github.com/UB-Mannheim/tesseract/wiki`

2) Create and activate a virtual env (PowerShell)
```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3) Run the API
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Open `http://localhost:8000/docs` for Swagger UI.

4) Inference
- Use the `POST /infer` endpoint and upload an image (`.png/.jpg`) of an invoice/resume/report.
- JSON response includes `document_type`, `fields_extracted`, `reasoning`, and `explainability` (with an `artifacts/heatmap.png`).

## Configuration
- Set `TRANSFORMERS_DISABLE=1` to skip models and use heuristic classification only.
- Set `ZSL_MODEL` to another MNLI zero-shot model if preferred.

## Notes
- This MVP focuses on image documents. PDF support can be added with PyMuPDF or pdf2image.
- The reasoning layer is intentionally simple; extend with rules or a small verifier model.
- For better explainability, integrate SHAP/LIME on a local text classifier trained on your dataset.

## Project Structure
```
app/
  main.py            # FastAPI app and orchestration
  ocr.py             # OCR via Tesseract
  preprocess.py      # Normalization and tokenization
  classify.py        # Zero-shot or heuristic classification
  extract.py         # Regex-based entity extraction per doc type
  reasoning.py       # Decision layer
  explain.py         # Heatmap + evidence words
  schemas.py         # Pydantic schemas
```

## Expected Output (example)
```json
{
  "document_type": "invoice",
  "fields_extracted": {
    "invoice_no": "INV-2025-321",
    "total_amount": "$58,400",
    "date": "10/20/2025"
  },
  "reasoning": { "decision": "Valid", "confidence_score": 0.8, "notes": "Total parsed: 58400.00" },
  "explainability": { "important_words": ["TOTAL", "$58,400"], "heatmap_path": "artifacts/heatmap.png" }
}
```

## Extending
- Swap OCR with EasyOCR or PaddleOCR for non-Latin scripts.
- Replace regex extraction with spaCy NER or LayoutLMv3/Donut for layout-aware extraction.
- Add RAG: index extracted text with a vector DB and answer questions.
- Voice layer: TTS summaries of extracted data.



