# backend/app/services/analysis/item_review_llm.py
"""
Point 5 (Extended): Review Komprehensif Per Soal menggunakan LLM
Mencakup typo, kalimat, relevansi, Bloom, ambiguitas, bias, dll
"""
import json
import re
import asyncio
from typing import List, Dict, Any
from ..ai.client import qwen_client
from ..ai.prompts import create_comprehensive_item_review_prompt


async def review_single_item_llm(
    question_text: str,
    bloom_level: str,
    difficulty: str,
    subject_name: str,
    grade: str,
    education_level: str,
    question_number: int
) -> Dict[str, Any]:
    """
    Review komprehensif satu soal menggunakan LLM Qwen
    Cek typo, kalimat, Bloom, ambiguitas, bias, jenjang, dll
    """
    try:
        prompt = create_comprehensive_item_review_prompt(
            question_text=question_text,
            bloom_level=bloom_level,
            difficulty=difficulty,
            subject_name=subject_name,
            grade=grade,
            education_level=education_level,
            question_number=question_number
        )

        response = await qwen_client.generate_question(prompt)

        if not response:
            return _default_review(question_number, question_text)

        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            result['source'] = 'llm'
            return result

        return _default_review(question_number, question_text)

    except Exception as e:
        print(f"LLM Item Review Error (Q{question_number}): {e}")
        return _default_review(question_number, question_text)


def _default_review(number: int, text: str) -> Dict[str, Any]:
    """Fallback jika LLM gagal"""
    # Rule-based minimal check
    has_question_mark = text.strip().endswith('?')
    word_count = len(text.split())
    issues = []

    if not has_question_mark:
        issues.append({
            'type': 'Kejelasan',
            'severity': 'Sedang',
            'description': 'Soal tidak diakhiri tanda tanya (?)',
            'location': text[-20:]
        })
    if word_count < 10:
        issues.append({
            'type': 'Kalimat',
            'severity': 'Sedang',
            'description': 'Soal terlalu pendek, konteks kurang',
            'location': text
        })

    return {
        'question_number': number,
        'overall_score': 70 if not issues else 50,
        'overall_verdict': 'Baik' if not issues else 'Perlu Perbaikan',
        'issues': issues,
        'typos_found': [],
        'suggested_rewrite': None,
        'bloom_match': True,
        'actual_bloom_level': 'Tidak divalidasi',
        'strengths': ['Tervalidasi rule-based'],
        'is_ready_to_use': len(issues) == 0,
        'source': 'rule-based-fallback'
    }


async def review_batch_items_llm(questions: List[Any]) -> Dict[str, Any]:
    """
    Review komprehensif batch soal menggunakan LLM
    Proses paralel untuk efisiensi
    """
    if not questions:
        return {
            'total': 0,
            'results': [],
            'summary': {},
            'ready_to_use': 0,
            'needs_revision': 0
        }

    total = len(questions)

    # Buat semua task review secara paralel (lebih cepat)
    tasks = []
    for q in questions:
        text = q.text if hasattr(q, 'text') else q.get('text', '')
        bloom = q.bloom_level if hasattr(q, 'bloom_level') else q.get('bloom_level', 'C3')
        difficulty = q.difficulty if hasattr(q, 'difficulty') else q.get('difficulty', 'Sedang')
        subject = q.subject if hasattr(q, 'subject') else q.get('subject', 'Umum')
        grade = q.grade if hasattr(q, 'grade') else q.get('grade', '10')
        level = q.level if hasattr(q, 'level') else q.get('level', 'sma')
        number = q.number if hasattr(q, 'number') else q.get('number', 0)

        tasks.append(review_single_item_llm(
            question_text=text,
            bloom_level=bloom,
            difficulty=difficulty,
            subject_name=subject,
            grade=grade,
            education_level=level,
            question_number=number
        ))

    # Jalankan semua review paralel
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # Filter exception
    clean_results = []
    for i, r in enumerate(results):
        if isinstance(r, Exception):
            print(f"Review exception for Q{i+1}: {r}")
            clean_results.append(_default_review(i + 1, ''))
        else:
            clean_results.append(r)

    # Hitung statistik
    scores = [r.get('overall_score', 0) for r in clean_results]
    avg_score = round(sum(scores) / total) if scores else 0

    ready = sum(1 for r in clean_results if r.get('is_ready_to_use', False))
    needs_revision = total - ready

    # Kumpulkan semua typo yang ditemukan
    all_typos = []
    for r in clean_results:
        typos = r.get('typos_found', [])
        if typos:
            all_typos.append({
                'question_number': r.get('question_number'),
                'typos': typos
            })

    # Kumpulkan soal yang perlu ditulis ulang
    rewrites_needed = []
    for r in clean_results:
        if r.get('suggested_rewrite'):
            rewrites_needed.append({
                'question_number': r.get('question_number'),
                'original_issues': [i['type'] for i in r.get('issues', [])],
                'suggested_rewrite': r.get('suggested_rewrite')
            })

    # Distribusi verdict
    verdict_dist = {
        'Sangat Baik': sum(1 for r in clean_results if r.get('overall_verdict') == 'Sangat Baik'),
        'Baik': sum(1 for r in clean_results if r.get('overall_verdict') == 'Baik'),
        'Perlu Perbaikan': sum(1 for r in clean_results if r.get('overall_verdict') == 'Perlu Perbaikan'),
        'Tidak Layak': sum(1 for r in clean_results if r.get('overall_verdict') == 'Tidak Layak'),
    }

    # Distribusi issue type
    issue_type_dist = {}
    for r in clean_results:
        for issue in r.get('issues', []):
            t = issue.get('type', 'Lainnya')
            issue_type_dist[t] = issue_type_dist.get(t, 0) + 1

    return {
        'total': total,
        'avg_score': avg_score,
        'ready_to_use': ready,
        'needs_revision': needs_revision,
        'ready_percentage': round(ready / total * 100),
        'verdict_distribution': verdict_dist,
        'issue_type_distribution': issue_type_dist,
        'typos_found': all_typos,
        'rewrites_needed': rewrites_needed,
        'results': clean_results,
        'summary': {
            'overall_status': (
                ' Semua soal siap digunakan'
                if ready == total
                else f'⚠ {needs_revision} soal perlu direvisi sebelum digunakan'
            ),
            'typo_summary': (
                f'⚠ Ditemukan typo pada {len(all_typos)} soal'
                if all_typos
                else ' Tidak ada typo terdeteksi'
            ),
            'rewrite_summary': (
                f'⚠ {len(rewrites_needed)} soal disarankan ditulis ulang'
                if rewrites_needed
                else ' Tidak ada soal yang perlu ditulis ulang'
            ),
            'top_issues': sorted(
                issue_type_dist.items(),
                key=lambda x: x[1],
                reverse=True
            )[:3]
        }
    }