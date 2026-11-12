# backend/app/services/analysis/review.py
"""
Point 5: Rancang Bangun Sistem Automated Item Reviewer
Verifikasi Kualitas Soal Berdasarkan Standar Nasional Pendidikan (SNP)
Permendikbud No. 23 Tahun 2016 tentang Standar Penilaian Pendidikan
"""
from typing import List, Dict, Any


SNP_CRITERIA = {
    'materi':     {'label': 'Kesesuaian Materi (SNP)',  'weight': 0.25},
    'konstruksi': {'label': 'Konstruksi Soal',           'weight': 0.25},
    'bahasa':     {'label': 'Kualitas Bahasa Indonesia', 'weight': 0.20},
    'kognitif':   {'label': 'Level Kognitif Bloom',      'weight': 0.30},
}

BLOOM_OPERATIONAL_VERBS = {
    'C1': ['sebutkan', 'tuliskan', 'identifikasi', 'definisikan', 'hafalkan', 'kenali', 'pilih'],
    'C2': ['jelaskan', 'parafrase', 'interpretasikan', 'ringkas', 'simpulkan', 'klasifikasikan', 'bandingkan'],
    'C3': ['terapkan', 'gunakan', 'demonstrasikan', 'selesaikan', 'hitung', 'konstruksi', 'rancang'],
    'C4': ['analisis', 'bedakan', 'kategorikan', 'bandingkan', 'kontraskan', 'identifikasi', 'petakan'],
    'C5': ['evaluasi', 'nilailah', 'kritik', 'justifikasi', 'rekomendasikan', 'validasi', 'pertahankan'],
    'C6': ['ciptakan', 'rancang', 'susun', 'kembangkan', 'desain', 'formulasikan', 'inovasi'],
}

BAD_LANGUAGE_INDICATORS = [
    'yg', 'tdk', 'dgn', 'tsb', 'dll', 'dsb', 'dll.', 'dsb.',
    'gak', 'nggak', 'aja', 'banget', 'kayak', 'gimana'
]

BLOOM_COGNITIVE_SCORES = {'C1': 60, 'C2': 70, 'C3': 75, 'C4': 85, 'C5': 90, 'C6': 95}


def check_operational_verb(question_text: str, bloom_level: str) -> Dict[str, Any]:
    """Cek kata kerja operasional sesuai level Bloom"""
    text_lower = question_text.lower()
    target_verbs = BLOOM_OPERATIONAL_VERBS.get(bloom_level.upper(), [])
    all_verbs = [v for verbs in BLOOM_OPERATIONAL_VERBS.values() for v in verbs]

    found_target = [v for v in target_verbs if v in text_lower]
    found_other = [v for v in all_verbs if v in text_lower and v not in target_verbs]

    score = 100 if found_target else (50 if found_other else 20)

    return {
        'score': score,
        'found_correct_verbs': found_target,
        'found_other_verbs': found_other,
        'recommendation': (
            f' Menggunakan kata kerja operasional {bloom_level} yang tepat' if found_target
            else f'⚠ Gunakan kata kerja {bloom_level}: {", ".join(target_verbs[:3])}'
        )
    }


def check_language_quality(question_text: str) -> Dict[str, Any]:
    """Cek kualitas bahasa Indonesia sesuai SNP"""
    text_lower = question_text.lower()
    bad_words = [w for w in BAD_LANGUAGE_INDICATORS if w in text_lower]
    ends_with_question = question_text.strip().endswith('?')
    word_count = len(question_text.split())
    appropriate_length = 15 <= word_count <= 80

    score = 100
    issues = []

    if bad_words:
        score -= 30
        issues.append(f'Hindari singkatan tidak baku: {", ".join(bad_words)}')
    if not ends_with_question:
        score -= 20
        issues.append('Soal harus diakhiri tanda tanya (?)')
    if not appropriate_length:
        score -= 15
        issues.append(f'Panjang soal kurang ideal ({word_count} kata, ideal: 15-80 kata)')

    return {
        'score': max(0, score),
        'ends_with_question': ends_with_question,
        'word_count': word_count,
        'appropriate_length': appropriate_length,
        'bad_words_found': bad_words,
        'issues': issues,
        'recommendation': ' Bahasa Indonesia baik dan benar' if not issues else f'⚠ {issues[0]}'
    }


def check_snp_compliance(question_text: str, bloom_level: str, subject: str) -> Dict[str, Any]:
    """Verifikasi kesesuaian soal dengan SNP Permendikbud No. 23/2016"""
    verb_check = check_operational_verb(question_text, bloom_level)
    language_check = check_language_quality(question_text)

    cognitive_score = BLOOM_COGNITIVE_SCORES.get(bloom_level.upper(), 75)

    word_count = len(question_text.split())
    material_score = min(100, 60 + (word_count * 0.8)) if word_count >= 10 else 40

    total_score = (
        material_score      * SNP_CRITERIA['materi']['weight'] +
        verb_check['score'] * SNP_CRITERIA['konstruksi']['weight'] +
        language_check['score'] * SNP_CRITERIA['bahasa']['weight'] +
        cognitive_score     * SNP_CRITERIA['kognitif']['weight']
    )

    # Kumpulkan semua issues
    all_issues = language_check['issues'].copy()
    if not verb_check['found_correct_verbs']:
        all_issues.append(verb_check['recommendation'])

    return {
        'snp_compliance_score': round(total_score),
        'criteria_scores': {
            'Kesesuaian Materi': round(material_score),
            'Konstruksi Soal': verb_check['score'],
            'Kualitas Bahasa': language_check['score'],
            'Level Kognitif': cognitive_score,
        },
        'verb_analysis': verb_check,
        'language_analysis': language_check,
        'issues': all_issues,
        'snp_status': ' Memenuhi SNP' if total_score >= 75 else '⚠ Perlu perbaikan untuk memenuhi SNP',
        'grade': (
            'A' if total_score >= 90 else
            'B' if total_score >= 80 else
            'C' if total_score >= 70 else
            'D'
        )
    }


def review_batch_items(questions: List[Any]) -> Dict[str, Any]:
    """Review batch soal berdasarkan SNP"""
    if not questions:
        return {'total_reviewed': 0, 'results': [], 'summary': {}}

    results = []
    total_snp_score = 0
    grade_dist = {'A': 0, 'B': 0, 'C': 0, 'D': 0}

    for q in questions:
        text = q.text if hasattr(q, 'text') else q.get('text', '')
        bloom = q.bloom_level if hasattr(q, 'bloom_level') else q.get('bloom_level', 'C3')
        subject = q.subject if hasattr(q, 'subject') else q.get('subject', '')
        number = q.number if hasattr(q, 'number') else q.get('number', 0)

        review = check_snp_compliance(text, bloom, subject)
        results.append({
            'question_number': number,
            'question_preview': text[:80] + '...' if len(text) > 80 else text,
            **review
        })

        total_snp_score += review['snp_compliance_score']
        grade_dist[review['grade']] = grade_dist.get(review['grade'], 0) + 1

    avg_score = round(total_snp_score / len(questions))
    meets_snp = sum(1 for r in results if r['snp_compliance_score'] >= 75)

    return {
        'total_reviewed': len(questions),
        'avg_snp_score': avg_score,
        'grade_distribution': grade_dist,
        'results': results,
        'summary': {
            'meets_snp': meets_snp,
            'needs_improvement': len(questions) - meets_snp,
            'overall_status': (
                ' Sebagian besar soal memenuhi SNP'
                if avg_score >= 75
                else '⚠ Banyak soal perlu diperbaiki untuk memenuhi SNP'
            )
        },
        'snp_reference': 'Permendikbud No. 23 Tahun 2016 tentang Standar Penilaian Pendidikan'
    }