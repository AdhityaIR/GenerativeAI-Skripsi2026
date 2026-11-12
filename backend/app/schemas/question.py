# backend/app/schemas/question.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class QuestionBase(BaseModel):
    text: str
    subject: str
    subject_code: str
    level: str
    grade: str
    bloom_level: str
    difficulty: str
    complexity: str
    word_count: int = 0
    quality_score: int = 0


class QuestionCreate(QuestionBase):
    number: int


class QuestionResponse(QuestionBase):
    id: str
    number: int
    created_at: str
    last_edited: Optional[str] = None
    source_chunk: Optional[str] = None

    class Config:
        from_attributes = True


class GenerateRequest(BaseModel):
    material_content: str
    subject_code: str
    level: str
    grade: str
    count: int = 10
    bloom_level: str = "mixed"


class GenerateResponse(BaseModel):
    success: bool
    questions: List[QuestionResponse]
    message: str


# ── Manual Review Schema ──────────────────────────────────────────────────────

class ManualReviewRequest(BaseModel):
    """
    Request body untuk endpoint POST /questions/review.
    Guru mengirim satu soal beserta tipe soalnya untuk dianalisis.
    """
    question_text: str
    question_type: str = "essay"    # pg | essay | isian


class RevisionMetrics(BaseModel):
    """
    Metrik BLEU-4 dan ROUGE-L antara soal asli vs soal hasil revisi AI.
    Referensi:
        BLEU-4  : Papineni et al. (2002), ACL 2002, pp. 311–318.
        ROUGE-L : Lin, C.Y. (2004), ACL Workshop 2004, pp. 74–81.
    Interpretasi:
        Skor tinggi → revisi AI tidak banyak mengubah soal (perubahan kecil)
        Skor rendah → revisi AI mengubah soal secara signifikan (perubahan besar)
    """
    bleu4: float
    rouge_l: float
    change_level: str               # 'minor' | 'moderate' | 'major'


class RevisionSuggestion(BaseModel):
    """Satu saran revisi dari AI beserta metrik perubahan."""
    severity: str
    instruction: str
    revised_question: str
    new_bloom_level: str
    pedagogical_rationale: str
    metrics: Optional[RevisionMetrics] = None


class ReviewScores(BaseModel):
    """Skor evaluasi soal berdasarkan 3 dimensi."""
    overall_quality: int
    bloom_alignment: int
    linguistic_clarity: int


class ManualReviewResponse(BaseModel):
    """
    Response lengkap untuk satu soal yang direview.
    Sesuai dengan type ManualReviewResponse di frontend (api.ts).
    """
    current_bloom_level: str
    confidence_score: float
    cognitive_weight_assessment: str
    quality_issues: List[str]
    revision_suggestions: List[RevisionSuggestion]
    scores: Optional[ReviewScores] = None


# ── Parse From File Schema ────────────────────────────────────────────────────

class ParsedQuestionItem(BaseModel):
    """Satu soal hasil identifikasi AI dari teks ekstraksi file."""
    text: str
    type: str   # 'essay' | 'pg' | 'isian'


class ParseFromFileRequest(BaseModel):
    """Request body untuk endpoint POST /questions/parse-from-file."""
    extracted_text: str


class ParseFromFileResponse(BaseModel):
    """Response dari AI setelah mengidentifikasi soal dari teks file."""
    success: bool
    questions: List[ParsedQuestionItem]
    total_found: int
    notes: Optional[str] = None
    message: str