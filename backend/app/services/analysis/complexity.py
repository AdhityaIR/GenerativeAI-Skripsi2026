# backend/app/services/analysis/complexity.py
"""
Point 1: Pemetaan Kompleksitas Linguistik dan Kognitif Soal Ujian
Cognitive Load Theory (Sweller, 1988) + Linguistic Complexity
"""
from typing import List, Dict, Any


# Cognitive Load Theory indicators
HIGH_COMPLEXITY_INDICATORS = [
    'hubungan', 'keterkaitan', 'implikasi', 'dampak', 'pengaruh',
    'sebab akibat', 'mengapa', 'bagaimana jika', 'apa yang terjadi',
    'bandingkan', 'bedakan', 'sintesis', 'integrasi', 'evaluasi',
    'buktikan', 'justifikasi', 'argumentasikan', 'analisis kritis'
]

MEDIUM_COMPLEXITY_INDICATORS = [
    'jelaskan', 'uraikan', 'deskripsikan', 'gambarkan', 'tentukan',
    'hitung', 'selesaikan', 'terapkan', 'gunakan', 'tunjukkan'
]

LOW_COMPLEXITY_INDICATORS = [
    'sebutkan', 'tuliskan', 'pilih', 'tandai', 'isi', 'lengkapi',
    'identifikasi', 'definisikan', 'hafalkan', 'ingat', 'recall'
]

# Intrinsic cognitive load berdasarkan level Bloom
BLOOM_COGNITIVE_LOAD = {
    'C1': {'load': 'Rendah',   'score': 20, 'description': 'Recall sederhana, beban kognitif minimal'},
    'C2': {'load': 'Rendah',   'score': 35, 'description': 'Pemahaman konsep, beban kognitif ringan'},
    'C3': {'load': 'Sedang',   'score': 50, 'description': 'Aplikasi prosedur, beban kognitif menengah'},
    'C4': {'load': 'Sedang',   'score': 65, 'description': 'Analisis multikomponen, beban kognitif sedang-tinggi'},
    'C5': {'load': 'Tinggi',   'score': 80, 'description': 'Evaluasi kritis, beban kognitif tinggi'},
    'C6': {'load': 'Tinggi',   'score': 95, 'description': 'Kreasi orisinal, beban kognitif sangat tinggi'},
}


def _calculate_question_complexity(q: Any) -> Dict[str, Any]:
    """Hitung kompleksitas kognitif satu soal"""
    text = q.text if hasattr(q, 'text') else q.get('text', '')
    bloom = (q.bloom_level if hasattr(q, 'bloom_level') else q.get('bloom_level', 'C3')).upper()
    word_count = q.word_count if hasattr(q, 'word_count') else q.get('word_count', len(text.split()))

    text_lower = text.lower()

    # Cek indikator kompleksitas
    high_found = [w for w in HIGH_COMPLEXITY_INDICATORS if w in text_lower]
    medium_found = [w for w in MEDIUM_COMPLEXITY_INDICATORS if w in text_lower]
    low_found = [w for w in LOW_COMPLEXITY_INDICATORS if w in text_lower]

    # Skor berbasis konten
    content_score = (len(high_found) * 30) + (len(medium_found) * 15) + (len(low_found) * 5)
    content_score = min(100, content_score)

    # Skor berbasis Bloom (intrinsic load)
    bloom_info = BLOOM_COGNITIVE_LOAD.get(bloom, BLOOM_COGNITIVE_LOAD['C3'])
    bloom_score = bloom_info['score']

    # Skor panjang soal (extraneous load)
    if word_count < 10:
        length_score = 20
    elif word_count < 25:
        length_score = 40
    elif word_count < 50:
        length_score = 60
    else:
        length_score = 80

    # Total weighted complexity
    total = round((bloom_score * 0.5) + (content_score * 0.3) + (length_score * 0.2))

    if total >= 70:
        level = 'Kompleks'
    elif total >= 40:
        level = 'Menengah'
    else:
        level = 'Sederhana'

    return {
        'complexity_level': level,
        'complexity_score': total,
        'bloom_load': bloom_info['load'],
        'bloom_load_score': bloom_score,
        'content_complexity_score': content_score,
        'high_complexity_indicators': high_found,
        'cognitive_load_description': bloom_info['description'],
    }


def analyze_cognitive_complexity(questions: List[Any]) -> Dict[str, Any]:
    """
    Analisis kompleksitas kognitif batch soal
    berdasarkan Cognitive Load Theory (Sweller)
    """
    if not questions:
        return {
            'total': 0,
            'avg_complexity_score': 0,
            'complexity_distribution': {'Sederhana': 0, 'Menengah': 0, 'Kompleks': 0},
            'recommendation': 'Tidak ada soal untuk dianalisis'
        }

    total = len(questions)
    results = []
    complexity_scores = []
    dist = {'Sederhana': 0, 'Menengah': 0, 'Kompleks': 0}

    for q in questions:
        number = q.number if hasattr(q, 'number') else q.get('number', 0)
        analysis = _calculate_question_complexity(q)
        complexity_scores.append(analysis['complexity_score'])
        dist[analysis['complexity_level']] += 1
        results.append({'question_number': number, **analysis})

    avg_score = round(sum(complexity_scores) / total, 1)

    # Rekomendasi berdasarkan distribusi
    recommendations = []
    if dist['Sederhana'] > total * 0.5:
        recommendations.append('⚠ Terlalu banyak soal sederhana, tingkatkan kompleksitas kognitif')
    if dist['Kompleks'] > total * 0.7:
        recommendations.append('⚠ Terlalu banyak soal kompleks, tambahkan soal menengah untuk scaffolding')
    if not recommendations:
        recommendations.append(' Variasi kompleksitas kognitif sudah baik')

    return {
        'total': total,
        'avg_complexity_score': avg_score,
        'complexity_distribution': dist,
        'results': results,
        'recommendations': recommendations,
        'overall_status': (
            ' Kompleksitas kognitif sesuai tahapan belajar siswa'
            if 30 <= avg_score <= 75
            else ' Perlu penyesuaian kompleksitas kognitif soal'
        ),
        'cognitive_load_theory': 'Berdasarkan Cognitive Load Theory'
    }