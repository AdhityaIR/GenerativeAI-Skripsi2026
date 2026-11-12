# backend/app/services/analysis/recommendation.py
"""
Feedback Loop Otomatis berbasis LLM (Point 7)
Implementasi Feedback Loop Otomatis dalam Penyusunan Soal Formatif
untuk Menjaga Relevansi Tahapan Kognitif Siswa
"""
import json
import re
from typing import List, Dict, Any
from ..ai.client import qwen_client
from ..ai.prompts import create_feedback_loop_prompt


IDEAL_DISTRIBUTION = {
    'sd':  {'bloom': {'C1': 30, 'C2': 40, 'C3': 20, 'C4': 10, 'C5': 0,  'C6': 0},  'difficulty': {'Rendah': 40, 'Sedang': 45, 'Tinggi': 15}, 'hots_target': 10},
    'smp': {'bloom': {'C1': 15, 'C2': 25, 'C3': 30, 'C4': 20, 'C5': 10, 'C6': 0},  'difficulty': {'Rendah': 25, 'Sedang': 50, 'Tinggi': 25}, 'hots_target': 30},
    'sma': {'bloom': {'C1': 5,  'C2': 15, 'C3': 20, 'C4': 30, 'C5': 20, 'C6': 10}, 'difficulty': {'Rendah': 20, 'Sedang': 45, 'Tinggi': 35}, 'hots_target': 60},
    'smk': {'bloom': {'C1': 5,  'C2': 15, 'C3': 25, 'C4': 30, 'C5': 15, 'C6': 10}, 'difficulty': {'Rendah': 20, 'Sedang': 50, 'Tinggi': 30}, 'hots_target': 55},
}


def _calc_distributions(questions: List[Any], total: int):
    bloom_actual = {'C1': 0, 'C2': 0, 'C3': 0, 'C4': 0, 'C5': 0, 'C6': 0}
    difficulty_actual = {'Rendah': 0, 'Sedang': 0, 'Tinggi': 0}
    for q in questions:
        bl = (q.bloom_level if hasattr(q, 'bloom_level') else q.get('bloom_level', 'C3')).upper()
        diff = q.difficulty if hasattr(q, 'difficulty') else q.get('difficulty', 'Sedang')
        if bl in bloom_actual:
            bloom_actual[bl] += 1
        if diff in difficulty_actual:
            difficulty_actual[diff] += 1
    return bloom_actual, difficulty_actual


async def generate_feedback_loop(
    questions: List[Any],
    education_level: str = 'sma'
) -> Dict[str, Any]:
    """
    Generate feedback loop otomatis menggunakan LLM Qwen
    untuk analisis dan rekomendasi perbaikan soal
    """
    if not questions:
        return {"feedback": [], "action_items": [], "next_steps": []}

    total = len(questions)
    ideal = IDEAL_DISTRIBUTION.get(education_level, IDEAL_DISTRIBUTION['sma'])

    bloom_actual, difficulty_actual = _calc_distributions(questions, total)

    bloom_percent = {bl: round(count / total * 100) for bl, count in bloom_actual.items()}
    difficulty_percent = {d: round(count / total * 100) for d, count in difficulty_actual.items()}

    hots_count = bloom_actual.get('C4', 0) + bloom_actual.get('C5', 0) + bloom_actual.get('C6', 0)
    lots_count = bloom_actual.get('C1', 0) + bloom_actual.get('C2', 0) + bloom_actual.get('C3', 0)
    hots_percent = round(hots_count / total * 100)
    lots_percent = round(lots_count / total * 100)
    hots_target = ideal['hots_target']

    avg_quality = round(sum(
        q.quality_score if hasattr(q, 'quality_score') else q.get('quality_score', 80)
        for q in questions
    ) / total)

    # ── Panggil LLM Qwen untuk feedback cerdas ──
    llm_feedback = None
    try:
        prompt = create_feedback_loop_prompt(
            questions_summary=str(total),
            bloom_distribution=bloom_actual,
            difficulty_distribution=difficulty_actual,
            education_level=education_level,
            quality_score=avg_quality,
            hots_percent=hots_percent,
            lots_percent=lots_percent
        )
        response = await qwen_client.generate_question(prompt)
        if response:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                llm_feedback = json.loads(json_match.group())
    except Exception as e:
        print(f"LLM Feedback Loop Error: {e}")

    # ── Fallback rule-based jika LLM gagal ──
    fallback_feedback = []
    fallback_actions = []

    bloom_ideal = ideal['bloom']
    for bloom_code, ideal_pct in bloom_ideal.items():
        actual_pct = bloom_percent.get(bloom_code, 0)
        gap = actual_pct - ideal_pct
        if gap > 15:
            fallback_feedback.append({
                "type": "warning",
                "dimension": "Taksonomi Bloom",
                "message": f"Level {bloom_code} terlalu banyak ({actual_pct}%, ideal: {ideal_pct}%)",
                "action": f"Kurangi soal {bloom_code}"
            })
            fallback_actions.append(f"Kurangi {gap}% soal level {bloom_code}")
        elif gap < -15:
            fallback_feedback.append({
                "type": "info",
                "dimension": "Taksonomi Bloom",
                "message": f"Level {bloom_code} kurang ({actual_pct}%, ideal: {ideal_pct}%)",
                "action": f"Tambahkan soal level {bloom_code}"
            })
            fallback_actions.append(f"Tambahkan {abs(gap)}% soal level {bloom_code}")

    if hots_percent < hots_target - 10:
        fallback_feedback.append({
            "type": "warning",
            "dimension": "HOTS/LOTS",
            "message": f"Proporsi HOTS rendah ({hots_percent}%, target: {hots_target}%)",
            "action": "Tambahkan soal C4-C6"
        })
        fallback_actions.append(f"Tambahkan {hots_target - hots_percent}% soal HOTS")

    # Khusus SD
    if education_level == 'sd' and lots_percent < 80:
        fallback_feedback.append({
            "type": "warning",
            "dimension": "Kesesuaian Jenjang SD",
            "message": f"Soal SD perlu didominasi LOTS ({lots_percent}%, ideal ≥80%)",
            "action": "Tambahkan soal C1-C3"
        })

    next_steps = (
        [" Distribusi sudah optimal", "Pertahankan pola ini"]
        if not fallback_actions
        else ["Generate ulang dengan pengaturan yang disesuaikan", "Lakukan analisis ulang setelah revisi"]
    )

    return {
        "education_level": education_level.upper(),
        "total_questions": total,
        "current_distribution": {
            "bloom": bloom_percent,
            "difficulty": difficulty_percent,
            "hots_percentage": hots_percent,
            "lots_percentage": lots_percent,
        },
        "ideal_distribution": {
            "bloom": bloom_ideal,
            "difficulty": ideal['difficulty'],
            "hots_target": hots_target,
            "lots_target": 100 - hots_target,
        },
        "gap_analysis": {
            "hots_gap": hots_percent - hots_target,
            "lots_gap": lots_percent - (100 - hots_target),
            "needs_adjustment": len(fallback_actions) > 0
        },
        # LLM feedback (lebih cerdas dan kontekstual)
        "llm_feedback": llm_feedback,
        # Fallback rule-based
        "feedback": fallback_feedback,
        "action_items": fallback_actions,
        "next_steps": next_steps,
        "feedback_summary": (
            llm_feedback.get('feedback_summary', '')
            if llm_feedback
            else (
                f"✅ Soal sudah sesuai tahapan kognitif {education_level.upper()}"
                if not fallback_actions
                else f"⚠ {len(fallback_actions)} penyesuaian diperlukan"
            )
        )
    }


async def generate_improvement_recommendations(
    questions: List[Any],
    bloom_dist: Dict,
    difficulty_dist: Dict,
    quality_score: int,
    education_level: str = 'sma'
) -> Dict[str, Any]:
    """Generate rekomendasi perbaikan komprehensif berbasis LLM"""
    total = len(questions)
    if total == 0:
        return {"recommendations": [], "priority": "Rendah"}

    ideal = IDEAL_DISTRIBUTION.get(education_level, IDEAL_DISTRIBUTION['sma'])
    ideal_hots = ideal['hots_target']

    hots = bloom_dist.get('C4', 0) + bloom_dist.get('C5', 0) + bloom_dist.get('C6', 0)
    lots = bloom_dist.get('C1', 0) + bloom_dist.get('C2', 0) + bloom_dist.get('C3', 0)
    hots_pct = round(hots / total * 100) if total > 0 else 0
    lots_pct = round(lots / total * 100) if total > 0 else 0

    # Rule-based recommendations sebagai base
    recommendations = []
    priority_score = 0

    if hots_pct < ideal_hots:
        recommendations.append({
            "priority": "Tinggi",
            "category": "Kognitif HOTS",
            "issue": f"Proporsi HOTS {hots_pct}% (target {ideal_hots}% untuk {education_level.upper()})",
            "action": f"Generate {ideal_hots - hots_pct}% soal tambahan level C4-C6",
            "impact": "Meningkatkan kemampuan berpikir tingkat tinggi siswa"
        })
        priority_score += 3

    if education_level == 'sd' and lots_pct < 80:
        recommendations.append({
            "priority": "Tinggi",
            "category": "Kesesuaian Jenjang SD",
            "issue": f"Soal SD perlu LOTS dominan, saat ini {lots_pct}%",
            "action": "Tambahkan soal C1-C3 untuk siswa SD",
            "impact": "Sesuai tahap perkembangan kognitif siswa SD"
        })
        priority_score += 3

    if quality_score < 75:
        recommendations.append({
            "priority": "Tinggi",
            "category": "Kualitas SNP",
            "issue": f"Skor kualitas {quality_score}% di bawah standar (75%)",
            "action": "Revisi soal dengan skor rendah",
            "impact": "Memastikan soal valid sesuai standar nasional"
        })
        priority_score += 3
    elif quality_score < 85:
        recommendations.append({
            "priority": "Sedang",
            "category": "Kualitas SNP",
            "issue": f"Skor kualitas {quality_score}% bisa ditingkatkan",
            "action": "Perbaiki struktur soal",
            "impact": "Meningkatkan validitas instrumen"
        })
        priority_score += 1

    if bloom_dist.get('C1', 0) > total * 0.3 and education_level != 'sd':
        recommendations.append({
            "priority": "Sedang",
            "category": "Distribusi Bloom",
            "issue": f"Terlalu banyak soal C1 untuk {education_level.upper()}",
            "action": "Kurangi soal recall (C1), ganti dengan C3-C4",
            "impact": "Mendorong kemampuan analisis siswa"
        })
        priority_score += 2

    if not recommendations:
        recommendations.append({
            "priority": "Info",
            "category": "Umum",
            "issue": "Tidak ada masalah signifikan",
            "action": f" Pertahankan pola distribusi untuk {education_level.upper()}",
            "impact": "Konsistensi kualitas instrumen penilaian"
        })

    # Suggested focus
    if education_level == 'sd':
        suggested_focus = ['C1', 'C2', 'C3'] if lots_pct < 80 else ['C2', 'C3', 'C4']
    elif education_level == 'smp':
        suggested_focus = ['C3', 'C4', 'C5'] if hots_pct < ideal_hots else ['C2', 'C3', 'C4']
    else:
        suggested_focus = ['C4', 'C5', 'C6'] if hots_pct < ideal_hots else ['C3', 'C4', 'C5']

    return {
        "total_recommendations": len(recommendations),
        "priority": "Tinggi" if priority_score >= 5 else "Sedang" if priority_score >= 2 else "Rendah",
        "recommendations": recommendations,
        "improvement_score": max(0, 100 - (priority_score * 10)),
        "next_iteration": {
            "suggested_bloom_focus": suggested_focus,
            "suggested_count": total,
            "feedback_applied": len(recommendations) > 0
        }
    }