# backend/app/services/analysis/linguistic.py
"""
Point 1: Pemetaan Kompleksitas Linguistik Soal Ujian
untuk Menjamin Kesesuaian Tahapan Belajar Siswa
"""
from typing import List, Dict, Any


COMPLEX_CONNECTORS = [
    'meskipun', 'walaupun', 'sekalipun', 'biarpun',
    'sehingga', 'akibatnya', 'oleh karena itu', 'dengan demikian',
    'namun demikian', 'akan tetapi', 'di sisi lain', 'sebaliknya',
    'berdasarkan', 'mengacu pada', 'merujuk pada', 'dalam konteks',
    'implikasi', 'konsekuensi', 'sebagai akibat'
]

ACADEMIC_WORDS = [
    'analisis', 'sintesis', 'evaluasi', 'implementasi', 'konsep',
    'hipotesis', 'teori', 'paradigma', 'metodologi', 'kontekstualisasi',
    'relevansi', 'signifikansi', 'implikasi', 'korelasi', 'validasi',
    'argumentasi', 'justifikasi', 'interpretasi', 'inferensi'
]

SIMPLE_WORDS = [
    'apa', 'siapa', 'kapan', 'dimana', 'sebutkan',
    'tuliskan', 'pilih', 'tandai', 'isi', 'lengkapi'
]

# Target kompleksitas linguistik per jenjang
LINGUISTIC_TARGETS = {
    'sd':  {'min_words': 10, 'max_words': 30, 'academic_ratio': 0.05, 'label': 'SD'},
    'smp': {'min_words': 15, 'max_words': 50, 'academic_ratio': 0.15, 'label': 'SMP'},
    'sma': {'min_words': 20, 'max_words': 70, 'academic_ratio': 0.25, 'label': 'SMA'},
    'smk': {'min_words': 20, 'max_words': 60, 'academic_ratio': 0.20, 'label': 'SMK'},
}


def _analyze_single(text: str, education_level: str = 'sma') -> Dict[str, Any]:
    text_lower = text.lower()
    words = text.split()
    word_count = len(words)

    found_complex = [w for w in COMPLEX_CONNECTORS if w in text_lower]
    found_academic = [w for w in ACADEMIC_WORDS if w in text_lower]
    found_simple = [w for w in SIMPLE_WORDS if w in text_lower]

    academic_ratio = len(found_academic) / max(word_count, 1)
    complexity_bonus = len(found_complex) * 10
    simple_penalty = len(found_simple) * 5

    score = min(100, max(0, 50 + (academic_ratio * 100) + complexity_bonus - simple_penalty))

    target = LINGUISTIC_TARGETS.get(education_level, LINGUISTIC_TARGETS['sma'])
    appropriate_length = target['min_words'] <= word_count <= target['max_words']

    if score >= 70:
        level = 'Tinggi'
    elif score >= 40:
        level = 'Sedang'
    else:
        level = 'Rendah'

    return {
        'word_count': word_count,
        'linguistic_score': round(score),
        'complexity_level': level,
        'appropriate_length': appropriate_length,
        'found_complex_connectors': found_complex,
        'found_academic_words': found_academic,
        'found_simple_words': found_simple,
    }


def analyze_linguistic(questions: List[Any]) -> Dict[str, Any]:
    """Analisis kompleksitas linguistik batch soal"""
    if not questions:
        return {
            'total': 0,
            'avg_word_count': 0,
            'avg_linguistic_score': 0,
            'complexity_distribution': {'Rendah': 0, 'Sedang': 0, 'Tinggi': 0},
            'length_distribution': {'Pendek': 0, 'Sedang': 0, 'Panjang': 0},
            'recommendation': 'Tidak ada soal untuk dianalisis'
        }

    total = len(questions)
    education_level = questions[0].level if hasattr(questions[0], 'level') else questions[0].get('level', 'sma')
    target = LINGUISTIC_TARGETS.get(education_level, LINGUISTIC_TARGETS['sma'])

    word_counts = []
    linguistic_scores = []
    complexity_dist = {'Rendah': 0, 'Sedang': 0, 'Tinggi': 0}
    results = []

    for q in questions:
        text = q.text if hasattr(q, 'text') else q.get('text', '')
        number = q.number if hasattr(q, 'number') else q.get('number', 0)
        analysis = _analyze_single(text, education_level)
        word_counts.append(analysis['word_count'])
        linguistic_scores.append(analysis['linguistic_score'])
        complexity_dist[analysis['complexity_level']] += 1
        results.append({'question_number': number, **analysis})

    avg_wc = round(sum(word_counts) / total, 1)
    avg_ls = round(sum(linguistic_scores) / total, 1)

    length_dist = {
        'Pendek': sum(1 for w in word_counts if w < target['min_words']),
        'Sedang': sum(1 for w in word_counts if target['min_words'] <= w <= target['max_words']),
        'Panjang': sum(1 for w in word_counts if w > target['max_words']),
    }

    recommendations = []
    if avg_wc < target['min_words']:
        recommendations.append(f'⚠ Soal terlalu pendek ({avg_wc} kata), tambahkan konteks untuk {target["label"]}')
    elif avg_wc > target['max_words']:
        recommendations.append(f'⚠ Soal terlalu panjang ({avg_wc} kata), sederhanakan untuk {target["label"]}')
    else:
        recommendations.append(f' Panjang soal sesuai untuk jenjang {target["label"]}')

    if complexity_dist['Rendah'] > total * 0.5:
        recommendations.append('⚠ Tingkatkan kompleksitas linguistik dengan kata kerja akademik')
    if complexity_dist['Tinggi'] >= total * 0.3:
        recommendations.append(' Kompleksitas linguistik sudah baik untuk HOTS')

    return {
        'total': total,
        'avg_word_count': avg_wc,
        'min_word_count': min(word_counts),
        'max_word_count': max(word_counts),
        'avg_linguistic_score': avg_ls,
        'complexity_distribution': complexity_dist,
        'length_distribution': length_dist,
        'results': results,
        'recommendations': recommendations,
        'overall_status': (
            ' Kompleksitas linguistik sesuai tahapan belajar siswa'
            if avg_ls >= 50
            else '⚠ Perlu peningkatan kompleksitas linguistik soal'
        ),
        'education_level': education_level.upper()
    }
    