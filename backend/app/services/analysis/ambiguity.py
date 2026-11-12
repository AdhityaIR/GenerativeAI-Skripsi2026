# backend/app/services/analysis/ambiguity.py
"""
Deteksi Ambiguitas dan Bias Kognitif (Point 4)
Cross-Verification LLM untuk Instrumen Penilaian Guru
"""
import json
import re
from typing import List, Dict, Any
from ..ai.client import qwen_client
from ..ai.prompts import create_ambiguity_check_prompt


# Rule-based: kata ambigu umum
AMBIGUOUS_KEYWORDS = [
    'mungkin', 'kadang', 'beberapa', 'dll', 'dsb', 'etc',
    'dan lain', 'sebagainya', 'sering', 'jarang', 'banyak',
    'sedikit', 'cukup', 'agak', 'lumayan', 'kira-kira'
]

# Kata kerja tidak operasional
VAGUE_VERBS = [
    'memahami', 'mengetahui', 'mengerti', 'merasakan',
    'mengapresiasi', 'mempercayai', 'familiar'
]


def _rule_based_check(text: str) -> Dict[str, Any]:
    """Rule-based ambiguity check sebagai fallback"""
    text_lower = text.lower()
    found_ambiguous = [w for w in AMBIGUOUS_KEYWORDS if w in text_lower]
    found_vague = [w for w in VAGUE_VERBS if w in text_lower]
    has_question_mark = '?' in text
    is_too_short = len(text.split()) < 10

    issues = []
    if found_ambiguous:
        issues.append(f"Kata ambigu ditemukan: {', '.join(found_ambiguous)}")
    if found_vague:
        issues.append(f"Kata kerja tidak operasional: {', '.join(found_vague)}")
    if not has_question_mark:
        issues.append("Soal tidak diakhiri tanda tanya (?)")
    if is_too_short:
        issues.append("Soal terlalu pendek, konteks kurang jelas")

    clarity_score = 100 - (len(found_ambiguous) * 15) - (len(found_vague) * 10)
    clarity_score = max(0, min(100, clarity_score))

    return {
        "ambiguity_score": 100 - clarity_score,
        "clarity_score": clarity_score,
        "bias_detected": False,
        "issues": issues,
        "suggestions": [f"Ganti '{w}' dengan kata yang lebih spesifik" for w in found_ambiguous[:2]],
        "overall_quality": (
            "Sangat Baik" if clarity_score >= 90 else
            "Baik" if clarity_score >= 75 else
            "Cukup" if clarity_score >= 60 else
            "Perlu Perbaikan"
        ),
        "source": "rule-based"
    }


async def detect_ambiguity_llm(
    question_text: str,
    bloom_level: str,
    subject_name: str
) -> Dict[str, Any]:
    """
    Deteksi ambiguitas dan bias kognitif menggunakan LLM
    dengan cross-verification antara rule-based dan LLM
    """
    # Step 1: Rule-based check
    rule_result = _rule_based_check(question_text)

    # Step 2: LLM cross-verification
    llm_result = None
    try:
        prompt = create_ambiguity_check_prompt(question_text, bloom_level, subject_name)
        response = await qwen_client.generate_question(prompt)
        if response:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                llm_result = json.loads(json_match.group())
                llm_result['source'] = 'llm'
    except Exception as e:
        print(f"LLM Ambiguity Detection Error: {e}")

    # Step 3: Cross-verification — gabungkan hasil rule + LLM
    if llm_result:
        # Ambil skor rata-rata dari rule-based dan LLM
        combined_clarity = round(
            (rule_result['clarity_score'] + llm_result.get('clarity_score', rule_result['clarity_score'])) / 2
        )
        combined_ambiguity = round(
            (rule_result['ambiguity_score'] + llm_result.get('ambiguity_score', rule_result['ambiguity_score'])) / 2
        )
        # Gabungkan issues dan suggestions
        all_issues = list(set(rule_result['issues'] + llm_result.get('issues', [])))
        all_suggestions = list(set(rule_result['suggestions'] + llm_result.get('suggestions', [])))

        return {
            "ambiguity_score": combined_ambiguity,
            "clarity_score": combined_clarity,
            "bias_detected": llm_result.get('bias_detected', False),
            "level_appropriate": llm_result.get('level_appropriate', True),
            "single_construct": llm_result.get('single_construct', True),
            "issues": all_issues,
            "suggestions": all_suggestions,
            "overall_quality": llm_result.get('overall_quality', rule_result['overall_quality']),
            "rule_based": rule_result,
            "llm_analysis": llm_result,
            "source": "cross-verification"
        }

    # Fallback: hanya rule-based
    return rule_result


async def analyze_batch_ambiguity(questions: List[Any]) -> Dict[str, Any]:
    """
    Analisis ambiguitas batch soal dengan LLM cross-verification
    """
    if not questions:
        return {
            'total': 0,
            'clarity_score': 0,
            'vague_count': 0,
            'clear_count': 0,
            'bias_detected_count': 0,
            'results': [],
            'recommendation': 'Tidak ada soal untuk dianalisis'
        }

    total = len(questions)
    results = []
    clarity_scores = []
    vague_questions = []
    clear_questions = []
    bias_count = 0

    for q in questions:
        text = q.text if hasattr(q, 'text') else q.get('text', '')
        number = q.number if hasattr(q, 'number') else q.get('number', 0)
        bloom_level = q.bloom_level if hasattr(q, 'bloom_level') else q.get('bloom_level', 'C3')
        subject = q.subject if hasattr(q, 'subject') else q.get('subject', 'Umum')

        # Panggil LLM cross-verification per soal
        analysis = await detect_ambiguity_llm(text, bloom_level, subject)

        clarity_scores.append(analysis['clarity_score'])
        if analysis.get('bias_detected'):
            bias_count += 1

        if analysis['clarity_score'] < 75:
            vague_questions.append(number)
        else:
            clear_questions.append(number)

        results.append({
            'question_number': number,
            'question_preview': text[:80] + '...' if len(text) > 80 else text,
            **analysis
        })

    avg_clarity = round(sum(clarity_scores) / total, 1) if clarity_scores else 0

    return {
        'total': total,
        'clarity_score': avg_clarity,
        'vague_count': len(vague_questions),
        'clear_count': len(clear_questions),
        'bias_detected_count': bias_count,
        'vague_questions': vague_questions[:5],
        'results': results,
        'recommendation': (
            ' Soal sudah jelas dan tidak ambigu'
            if avg_clarity >= 80
            else f'⚠ {len(vague_questions)} soal berpotensi ambigu, perlu diperbaiki'
        ),
        'bias_summary': (
            f'⚠ {bias_count} soal terdeteksi mengandung bias kognitif'
            if bias_count > 0
            else ' Tidak ada bias kognitif terdeteksi'
        )
    }