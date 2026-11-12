# backend/app/api/v1/analysis.py
"""
Dashboard Evaluasi Soal - 7 Dimensi Analisis
Point 6: Pengembangan Dashboard Evaluasi Soal Mandiri bagi Guru
Berbasis Chain-of-Thought Prompting pada LLM
"""
from fastapi import APIRouter
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

# Point 3: Validasi Bloom via LLM
from ...services.analysis.bloom import (
    calculate_bloom_distribution, calculate_avg_bloom,
    get_bloom_recommendation, validate_batch_bloom
)
# Point 2: Audit Kesulitan via LLM
from ...services.analysis.difficulty import (
    calculate_difficulty_distribution, calculate_avg_difficulty,
    get_difficulty_recommendation, audit_batch_difficulty
)
# Point 1: Kompleksitas Kognitif
from ...services.analysis.complexity import analyze_cognitive_complexity
# Point 4: Ambiguitas + Cross-Verification LLM
from ...services.analysis.ambiguity import analyze_batch_ambiguity
# Point 5: Automated Item Reviewer (SNP) + LLM Review
from ...services.analysis.review import review_batch_items
from ...services.analysis.item_review_llm import review_batch_items_llm
# Point 7: Feedback Loop LLM
from ...services.analysis.recommendation import generate_feedback_loop, generate_improvement_recommendations
# Point 1: Kompleksitas Linguistik
from ...services.analysis.linguistic import analyze_linguistic as linguistic_service
# Semantic Similarity
from ...services.analysis.semantic import evaluate_batch_semantic
# BLEU-4 & ROUGE-L — Papineni et al. (2002) & Lin (2004)
from ...services.analysis.metric import evaluate_batch_metrics
import uuid

router = APIRouter()


# ─── Schemas ──────────────────────────────────────────────────────────────────

class QuestionData(BaseModel):
    id: str
    number: int
    text: str
    subject: str
    subject_code: str
    level: str
    grade: str
    bloom_level: str
    difficulty: str
    complexity: str
    word_count: int = 0
    quality_score: int = 80


class BatchAnalysisRequest(BaseModel):
    questions: List[QuestionData]
    material_content: Optional[str] = ''


class SemanticRequest(BaseModel):
    questions: List[QuestionData]
    material_content: Optional[str] = ''


# ─── Helpers ──────────────────────────────────────────────────────────────────

def calc_avg_bloom(questions: List[QuestionData]) -> str:
    if not questions:
        return 'C3'
    values = {'C1': 1, 'C2': 2, 'C3': 3, 'C4': 4, 'C5': 5, 'C6': 6}
    total = sum(values.get(q.bloom_level.upper(), 3) for q in questions)
    avg = total / len(questions)
    for threshold, lvl in [(5.5, 'C6'), (4.5, 'C5'), (3.5, 'C4'), (2.5, 'C3'), (1.5, 'C2')]:
        if avg >= threshold:
            return lvl
    return 'C1'


def calc_avg_difficulty(questions: List[QuestionData]) -> str:
    if not questions:
        return 'Sedang'
    values = {'Rendah': 1, 'Sedang': 2, 'Tinggi': 3}
    total = sum(values.get(q.difficulty, 2) for q in questions)
    avg = total / len(questions)
    if avg >= 2.5:
        return 'Tinggi'
    elif avg >= 1.5:
        return 'Sedang'
    return 'Rendah'


# ─── Main Endpoint: 7 Dimensi ─────────────────────────────────────────────────

@router.post("/batch")
async def analyze_questions(request: BatchAnalysisRequest):
    """
    Analisis 7 Dimensi Soal — semua berbasis LLM + Rule-based
    Point 6: Dashboard Evaluasi Soal Mandiri bagi Guru

    Tambahan: BLEU-4 & ROUGE-L untuk evaluasi kualitas soal generate
    terhadap materi sumber (bila material_content tersedia).
    Referensi:
        BLEU-4  : Papineni et al. (2002), ACL 2002, pp. 311–318.
        ROUGE-L : Lin, C.Y. (2004), ACL Workshop 2004, pp. 74–81.
    """
    questions = request.questions
    material_content = request.material_content or ''

    if not questions:
        return {'success': False, 'message': 'Tidak ada soal untuk dianalisis'}

    total = len(questions)
    education_level = questions[0].level if questions else 'sma'

    # Hitung distribusi dasar
    bloom_dist = calculate_bloom_distribution([q.dict() for q in questions])
    difficulty_dist = calculate_difficulty_distribution([q.dict() for q in questions])

    complexity_dist = {'Sederhana': 0, 'Menengah': 0, 'Kompleks': 0}
    for q in questions:
        if q.complexity in complexity_dist:
            complexity_dist[q.complexity] += 1

    hots_count = sum(1 for q in questions if q.bloom_level.upper() in {'C4', 'C5', 'C6'})
    lots_count = sum(1 for q in questions if q.bloom_level.upper() in {'C1', 'C2', 'C3'})
    hots_pct = round(hots_count / total * 100)
    lots_pct = round(lots_count / total * 100)
    avg_quality = round(sum(q.quality_score for q in questions) / total)

    # ── DIMENSI 1: Taksonomi Bloom + Validasi LLM (Point 3) ──────────────────
    bloom_validation = await validate_batch_bloom(questions)
    dim1_bloom = {
        'distribution': bloom_dist,
        'avg_level': calc_avg_bloom(questions),
        'hots_count': hots_count,
        'lots_count': lots_count,
        'hots_percentage': hots_pct,
        'lots_percentage': lots_pct,
        'recommendation': get_bloom_recommendation(bloom_dist, total),
        'llm_validation': bloom_validation,
    }

    # ── DIMENSI 2: Audit Kesulitan berbasis LLM (Point 2) ─────────────────────
    dim2_difficulty = await audit_batch_difficulty(questions, education_level)
    dim2_difficulty['recommendation'] = get_difficulty_recommendation(difficulty_dist, total)

    # ── DIMENSI 3: Kompleksitas Kognitif (Point 1) ────────────────────────────
    dim3_complexity = analyze_cognitive_complexity(questions)

    # ── DIMENSI 4: Kompleksitas Linguistik (Point 1) ──────────────────────────
    dim4_linguistic = linguistic_service(questions)

    # ── DIMENSI 5: Deteksi Ambiguitas Cross-Verification LLM (Point 4) ────────
    dim5_ambiguity = await analyze_batch_ambiguity(questions)

    # ── DIMENSI 6: Automated Item Reviewer SNP (Point 5) ──────────────────────
    snp_review = review_batch_items(questions)
    llm_review = await review_batch_items_llm(questions)
    dim6_review = {**snp_review, 'llm_review': llm_review}

    # ── DIMENSI 7: Feedback Loop LLM (Point 7) ────────────────────────────────
    dim7_recommendation = await generate_feedback_loop(questions, education_level)
    improvement = await generate_improvement_recommendations(
        questions, bloom_dist, difficulty_dist, avg_quality, education_level
    )
    dim7_recommendation['improvement'] = improvement

    # ── BONUS: Evaluasi Semantik (Sentence Transformers) ──────────────────────
    dim8_semantic = evaluate_batch_semantic(
        questions, material_content, session_id=str(uuid.uuid4())
    )

    # ── BONUS 2: BLEU-4 & ROUGE-L (Papineni et al., 2002 & Lin, 2004) ─────────
    # Hanya dihitung jika material_content tersedia
    # Candidate = soal generate, Reference = materi sumber
    dim9_nlp_metrics = None
    if material_content.strip():
        dim9_nlp_metrics = evaluate_batch_metrics(
            questions=questions,
            material_content=material_content,
        )

    # Susun response
    result = {
        'success': True,
        'message': f'Analisis dimensi untuk {total} soal selesai',
        'stats': {
            'total_questions': total,
            'avg_bloom': calc_avg_bloom(questions),
            'avg_difficulty': calc_avg_difficulty(questions),
            'quality_score': avg_quality,
            'hots_count': hots_count,
            'lots_count': lots_count,
            'hots_percentage': hots_pct,
            'lots_percentage': lots_pct,
            'bloom_distribution': bloom_dist,
            'difficulty_distribution': difficulty_dist,
            'complexity_distribution': complexity_dist,
        },
        'dimensions': {
            'bloom': dim1_bloom,
            'difficulty': dim2_difficulty,
            'complexity': dim3_complexity,
            'linguistic': dim4_linguistic,
            'ambiguity': dim5_ambiguity,
            'item_review': dim6_review,
            'recommendation': dim7_recommendation,
            'semantic': dim8_semantic,
        }
    }

    # Tambahkan NLP metrics jika tersedia
    if dim9_nlp_metrics:
        result['dimensions']['nlp_metrics'] = dim9_nlp_metrics
        result['stats']['avg_bleu4'] = dim9_nlp_metrics.get('avg_bleu4_percent', 0)
        result['stats']['avg_rouge_l'] = dim9_nlp_metrics.get('avg_rouge_l_percent', 0)

    return result


# ─── Semantic Endpoint ─────────────────────────────────────────────────────────

@router.post("/semantic")
async def analyze_semantic(request: SemanticRequest):
    """Evaluasi semantik standalone"""
    questions = request.questions
    if not questions:
        return {'success': False, 'message': 'Tidak ada soal'}
    result = evaluate_batch_semantic(questions, request.material_content or '')
    return {'success': True, 'message': f'Evaluasi semantik {len(questions)} soal selesai', **result}


# ─── Individual Endpoints ──────────────────────────────────────────────────────

@router.get("/bloom")
async def analyze_bloom():
    return {"success": True, "message": "Bloom analysis endpoint - Point 3"}

@router.get("/difficulty")
async def analyze_difficulty():
    return {"success": True, "message": "Difficulty analysis endpoint - Point 2"}

@router.get("/linguistic")
async def analyze_linguistic_endpoint():
    return {"success": True, "message": "Linguistic analysis endpoint - Point 1"}

@router.get("/ambiguity")
async def analyze_ambiguity():
    return {"success": True, "message": "Ambiguity analysis endpoint - Point 4"}

@router.get("/review")
async def item_review():
    return {"success": True, "message": "Item review endpoint - Point 5"}

@router.get("/recommendation")
async def get_recommendations():
    return {"success": True, "message": "Recommendation endpoint - Point 7"}

@router.get("/semantic")
async def semantic_endpoint():
    return {"success": True, "message": "Semantic analysis endpoint"}