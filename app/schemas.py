from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class FieldExtraction(BaseModel):
    name: str
    value: Any
    confidence: float
    evidence_tokens: List[str] = []


class ReasoningDecision(BaseModel):
    decision: str
    confidence_score: float
    notes: Optional[str] = None


class Explainability(BaseModel):
    important_words: List[str] = []
    heatmap_path: Optional[str] = None


class InferenceResult(BaseModel):
    document_type: str
    fields_extracted: Dict[str, Any]
    fields_debug: List[FieldExtraction] = []
    reasoning: ReasoningDecision
    explainability: Explainability



