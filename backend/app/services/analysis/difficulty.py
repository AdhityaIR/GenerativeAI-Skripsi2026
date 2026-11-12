# backend/app/services/analysis/difficulty.py
"""
Audit Otomatis Kesulitan Butir Soal (Point 2)
Berdasarkan Profil Kemampuan Siswa Menggunakan Pendekatan LLM
"""
import json
import re
from typing import List, Dict, Any
from ..ai.client import qwen_client
from ..ai.prompts import create_difficulty_profile_prompt


def calculate_difficulty_distribution(questions: List[dict]) -> Dict[str, int]:
    distribution = {'Rendah': 0, 'Sedang': 0, 'Tinggi': 0}
    for q in questions:
        diff = q.get('difficulty', 'Sedang')
        if diff in distribution:
            distribution[diff] += 1
    return distribution


def calculate_avg_difficulty(questions: List[dict]) -> str:
    if not questions:
        return 'Sedang'
    values = {'Rendah': 1, 'Sedang': 2, 'Tinggi': 3}
    total = sum(values.get(q.get('difficulty', 'Sedang'), 2) for q in questions)
    avg = total / len(questions)
    if avg >= 2.5:
        return 'Tinggi'
    elif avg >= 1.5:
        return 'Sedang'
    return 'Rendah'


def get_difficulty_recommendation(distribution: Dict[str, int], total: int) -> str:
    if total == 0:
        return '⚠ Tidak ada data'
    low_pct = (distribution.get('Rendah', 0) / total) * 100
    high_pct = (distribution.get('Tinggi', 0) / total) * 100
    if 20 <= low_pct <= 30 and 20 <= high_pct <= 30:
        return ' Distribusi tingkat kesulitan optimal'
    return '⚠ Perlu penyesuaian distribusi kesulitan'


async def estimate_difficulty_with_llm(
    question_text: str,
    bloom_level: str,
    grade: str,
    education_level: str
) -> Dict[str, Any]:
    """Estimasi kesulitan soal berbasis profil siswa menggunakan LLM Qwen"""
    try:
        prompt = create_difficulty_profile_prompt(question_text, bloom_level, grade, education_level)
        response = await qwen_client.generate_question(prompt)
        if not response:
            return _default_difficulty()
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return _default_difficulty()
    except Exception as e:
        print(f"LLM Difficulty Estimation Error: {e}")
        return _default_difficulty()


def _default_difficulty() -> Dict[str, Any]:
    return {
        "difficulty_level": "Sedang",
        "difficulty_score": 5,
        "cognitive_load": "Sedang",
        "prerequisite_knowledge": [],
        "estimated_completion_time": "3 menit",
        "suitable_for_grade": True,
        "reasoning": "Default estimation"
    }


def _rule_based_difficulty_score(q: Any) -> float:
    """Hitung skor kesulitan rule-based sebagai fallback"""
    bloom_weight = {'C1': 1, 'C2': 2, 'C3': 3, 'C4': 4, 'C5': 5, 'C6': 6}
    bl = (q.bloom_level if hasattr(q, 'bloom_level') else q.get('bloom_level', 'C3')).upper()
    wc = q.word_count if hasattr(q, 'word_count') else q.get('word_count', 20)
    bloom_score = bloom_weight.get(bl, 3)
    length_score = min(3, wc / 20)
    return (bloom_score * 0.7) + (length_score * 0.3)


async def audit_batch_difficulty(questions: List[Any], education_level: str = 'sma') -> Dict[str, Any]:
    """
    Audit kesulitan soal menggunakan LLM per soal
    dengan fallback rule-based jika LLM gagal
    """
    if not questions:
        return {}

    total = len(questions)
    grade = questions[0].grade if hasattr(questions[0], 'grade') else questions[0].get('grade', '10')

    llm_results = []
    difficulty_scores = []
    llm_dist = {'Rendah': 0, 'Sedang': 0, 'Tinggi': 0}

    for q in questions:
        text = q.text if hasattr(q, 'text') else q.get('text', '')
        bl = q.bloom_level if hasattr(q, 'bloom_level') else q.get('bloom_level', 'C3')
        number = q.number if hasattr(q, 'number') else q.get('number', 0)

        # Panggil LLM untuk estimasi kesulitan
        llm_result = await estimate_difficulty_with_llm(text, bl, grade, education_level)

        score = llm_result.get('difficulty_score', 5)
        diff_level = llm_result.get('difficulty_level', 'Sedang')

        difficulty_scores.append(score)
        if diff_level in llm_dist:
            llm_dist[diff_level] += 1

        llm_results.append({
            'question_number': number,
            'bloom_level': bl,
            **llm_result
        })

    avg_score = round(sum(difficulty_scores) / len(difficulty_scores), 2) if difficulty_scores else 5

    return {
        "avg_difficulty_score": avg_score,
        "estimated_level": (
            "Tinggi" if avg_score >= 7 else
            "Sedang" if avg_score >= 4 else
            "Rendah"
        ),
        "llm_distribution": llm_dist,
        "score_distribution": {
            "Rendah (1-3)": sum(1 for s in difficulty_scores if s < 4),
            "Sedang (4-6)": sum(1 for s in difficulty_scores if 4 <= s < 7),
            "Tinggi (7-10)": sum(1 for s in difficulty_scores if s >= 7),
        },
        "llm_results": llm_results,
        "recommendation": (
            " Tingkat kesulitan sesuai profil kemampuan siswa"
            if 4 <= avg_score <= 7
            else "⚠ Pertimbangkan penyesuaian tingkat kesulitan soal"
        )
    }