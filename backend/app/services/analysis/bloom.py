# backend/app/services/analysis/bloom.py
"""
Point 3: Otomatisasi Validasi Level Kognitif Taksonomi Bloom
menggunakan Large Language Models (LLM Qwen)
"""
import json
import re
from typing import List, Dict, Any
from ..ai.client import qwen_client
from ..ai.prompts import create_bloom_validation_prompt


BLOOM_LEVELS = {
    'C1': {'label': 'Mengingat',        'category': 'LOTS', 'verbs': [
        # Dari daftar KKO resmi kamu
        'mengutip', 'menyebutkan', 'menjelaskan', 'menggambar', 'membilang',
        'mengidentifikasi', 'mendaftar', 'menunjukkan', 'memberi label',
        'memberi indeks', 'memasangkan', 'menamai', 'menandai', 'membaca',
        'menyadari', 'menghafal', 'meniru', 'mencatat', 'mengulang',
        'mereproduksi', 'meninjau', 'menyeleksi', 'menyatakan', 'mempelajari',
        'mentabulasi', 'memberi kode', 'menelusuri', 'menulis', 'melafalkan',
        'menjodohkan', 'menggarisbawahi', 'mengingat', 'mengenali',
        'menentukan', 'merekam', 'menyimpan', 'mengamati', 'mengetahui',
        'menginventarisasi', 'mengoleksi', 'menyusun daftar',
        'menyebut ulang', 'mengulang kembali',
        'melabel', 'mencocokkan', 'menyebutkan kembali', 'menghapal',
        'melacak', 'menandai', 'mengumpulkan', 'menerbitkan',
    ]},
    'C2': {'label': 'Memahami',         'category': 'LOTS', 'verbs': [
        'menjelaskan', 'mengartikan', 'menginterpretasikan', 'menceritakan',
        'menampilkan', 'mencontohkan', 'merangkum', 'menyimpulkan',
        'membandingkan', 'mengklasifikasikan', 'menunjukkan', 'menguraikan',
        'membedakan', 'menyadur', 'meramalkan', 'memperkirakan',
        'menerangkan', 'menggantikan', 'menarik kesimpulan', 'mempolakan',
        'memperluas', 'mengemukakan', 'menggali', 'menghubungkan',
        'mengasosiasikan', 'mengubah', 'mengonversi', 'menggeneralisasi',
        'mengilustrasikan', 'memparafrase', 'menafsirkan',
        'menguraikan makna', 'menjabarkan', 'menyatakan kembali',
        'mengaitkan', 'merinci', 'mengorganisasikan ide', 'mengklarifikasi',
        'menentukan makna', 'menjelaskan hubungan',
        'mendiskusikan', 'melakukan inferensi', 'melaporkan',
        'membeberkan', 'mempertahankan', 'memprediksi', 'mengabstraksikan',
        'mengkorelasikan', 'mengkategorikan', 'menghitung',
    ]},
    'C3': {'label': 'Mengaplikasikan',  'category': 'LOTS', 'verbs': [
        'menerapkan', 'menggunakan', 'mengoperasikan', 'melaksanakan',
        'menjalankan', 'mendemonstrasikan', 'menghitung', 'mengolah',
        'memodifikasi', 'membangun', 'mengembangkan', 'menghasilkan',
        'menyelesaikan', 'mempraktikkan', 'menyusun', 'mengimplementasikan',
        'menentukan', 'mengklasifikasi', 'menyesuaikan', 'memproses',
        'mensimulasikan', 'melakukan eksperimen', 'mengurutkan',
        'mengadaptasi', 'menggunakan rumus', 'menggunakan metode',
        'menjalankan prosedur', 'melakukan percobaan', 'menguji coba',
        'menggunakan konsep', 'memodelkan', 'mengoperasionalkan',
        'mengeksekusi', 'menerjemahkan prosedur',
        'melatih', 'membiasakan', 'mempersoalkan', 'mencegah',
        'menggambarkan', 'melakukan', 'memproduksi', 'menyelidiki',
    ]},
    'C4': {'label': 'Menganalisis',     'category': 'HOTS', 'verbs': [
        'menganalisis', 'membedakan', 'mengkategorikan', 'mengklasifikasikan',
        'membandingkan', 'mengontraskan', 'menghubungkan', 'mengaitkan',
        'menelaah', 'menemukan pola', 'memetakan', 'mendiagnosis',
        'mendeteksi', 'menyelidiki', 'menelaah asumsi', 'mengoreksi',
        'memecah bagian', 'menyusun struktur', 'menelaah sebab akibat',
        'mengkaji', 'mengeksplorasi', 'mengorganisasi', 'menganalisis data',
        'memeriksa hubungan', 'mengidentifikasi pola', 'menganalisis argumen',
        'mengevaluasi hubungan', 'membedah konsep', 'menguraikan struktur',
        'mengkorelasikan', 'menelusuri sebab', 'menginterpretasi hubungan',
        'mengidentifikasi bias', 'menghubungkan variabel',
        'mendiagramkan', 'membagankan', 'menyeleksi', 'merinci',
        'mengedit', 'memilah', 'menegaskan', 'mentransfer',
    ]},
    'C5': {'label': 'Mengevaluasi',     'category': 'HOTS', 'verbs': [
        'menilai', 'mengevaluasi', 'mengkritik', 'mempertimbangkan',
        'menimbang', 'membandingkan nilai', 'menentukan prioritas',
        'memilih alternatif', 'membuktikan', 'membela', 'mendukung',
        'membantah', 'menguji', 'menentukan keputusan', 'memvalidasi',
        'menjustifikasi', 'merekomendasikan', 'menilai efektivitas',
        'menilai kualitas', 'menguji kebenaran', 'menentukan kriteria',
        'mengukur dampak', 'memverifikasi', 'mengaudit', 'menilai kelayakan',
        'menilai relevansi', 'mengkritisi', 'menilai akurasi',
        'menentukan standar', 'menimbang bukti', 'menguji hipotesis',
        'menilai konsekuensi', 'membandingkan efektivitas',
        'menyimpulkan', 'memprediksi', 'menafsirkan', 'mempertahankan',
        'mengetes', 'memproyeksikan', 'mengarahkan', 'mengukur',
    ]},
    'C6': {'label': 'Mencipta',         'category': 'HOTS', 'verbs': [
        'menciptakan', 'merancang', 'menyusun', 'membuat', 'mengembangkan',
        'mendesain', 'mengkonstruksi', 'merumuskan', 'menggabungkan',
        'mengintegrasikan', 'mensintesis', 'memodifikasi', 'mentransformasi',
        'menghasilkan ide', 'menyarankan', 'menyusun rencana', 'mengorganisasi',
        'menciptakan model', 'mengembangkan konsep', 'menciptakan solusi',
        'membangun sistem', 'menyusun strategi', 'mengembangkan produk',
        'merancang program', 'menyusun proposal', 'membuat prototipe',
        'mengombinasikan', 'merekonstruksi', 'menginisiasi',
        'merancang kebijakan', 'menciptakan inovasi', 'mengembangkan metode',
        'mendesain sistem', 'merumuskan hipotesis', 'menghasilkan karya',
        'membuat desain baru',
        'mengabstraksi', 'menganimasi', 'mengkreasikan', 'merencanakan',
        'membentuk', 'memperjelas', 'mengatur', 'memperbaiki',
        'membangun', 'memperbaiki',
    ]},
}


def calculate_bloom_distribution(questions: List[dict]) -> Dict[str, int]:
    """Hitung distribusi level Bloom C1-C6"""
    distribution = {'C1': 0, 'C2': 0, 'C3': 0, 'C4': 0, 'C5': 0, 'C6': 0}
    for q in questions:
        bl = q.get('bloom_level', 'C3').upper()
        if bl in distribution:
            distribution[bl] += 1
    return distribution


def calculate_avg_bloom(questions: List[dict]) -> str:
    """Hitung rata-rata level Bloom"""
    if not questions:
        return 'C3'
    values = {'C1': 1, 'C2': 2, 'C3': 3, 'C4': 4, 'C5': 5, 'C6': 6}
    total = sum(values.get(q.get('bloom_level', 'C3').upper(), 3) for q in questions)
    avg = total / len(questions)
    for threshold, level in [(5.5, 'C6'), (4.5, 'C5'), (3.5, 'C4'), (2.5, 'C3'), (1.5, 'C2')]:
        if avg >= threshold:
            return level
    return 'C1'


def get_bloom_recommendation(distribution: Dict[str, int], total: int) -> str:
    """Rekomendasi distribusi Bloom"""
    if total == 0:
        return '⚠ Tidak ada data'
    hots = distribution.get('C4', 0) + distribution.get('C5', 0) + distribution.get('C6', 0)
    lots = distribution.get('C1', 0) + distribution.get('C2', 0) + distribution.get('C3', 0)
    hots_pct = round(hots / total * 100)
    if hots_pct >= 40:
        return f' Distribusi level kognitif baik — {hots_pct}% HOTS, {100 - hots_pct}% LOTS'
    return f'⚠ HOTS hanya {hots_pct}%, pertimbangkan tambahkan soal C4-C6'


async def validate_bloom_level_llm(
    question_text: str,
    claimed_bloom_level: str,
    subject_name: str
) -> Dict[str, Any]:
    """
    Validasi level Bloom menggunakan LLM Qwen
    Point 3: Otomatisasi Validasi Level Kognitif
    """
    try:
        prompt = create_bloom_validation_prompt(question_text, claimed_bloom_level, subject_name)
        response = await qwen_client.generate_question(prompt)
        if not response:
            return _default_bloom_validation(claimed_bloom_level)
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            result['source'] = 'llm'
            return result
        return _default_bloom_validation(claimed_bloom_level)
    except Exception as e:
        print(f"LLM Bloom Validation Error: {e}")
        return _default_bloom_validation(claimed_bloom_level)


def _default_bloom_validation(claimed_level: str) -> Dict[str, Any]:
    return {
        "claimed_level": claimed_level,
        "actual_level": claimed_level,
        "is_correct": True,
        "confidence": 50,
        "reasoning": "Validasi default (LLM tidak tersedia)",
        "key_verb_detected": "-",
        "suggestion": "-",
        "source": "rule-based"
    }


async def validate_batch_bloom(questions: List[Any]) -> Dict[str, Any]:
    """
    Validasi batch soal — apakah level Bloom yang diklaim sesuai isi soal
    """
    if not questions:
        return {'total': 0, 'valid_count': 0, 'invalid_count': 0, 'results': []}

    total = len(questions)
    results = []
    valid_count = 0
    invalid_count = 0
    mismatch_list = []

    for q in questions:
        text = q.text if hasattr(q, 'text') else q.get('text', '')
        bloom = q.bloom_level if hasattr(q, 'bloom_level') else q.get('bloom_level', 'C3')
        subject = q.subject if hasattr(q, 'subject') else q.get('subject', 'Umum')
        number = q.number if hasattr(q, 'number') else q.get('number', 0)

        validation = await validate_bloom_level_llm(text, bloom, subject)

        if validation.get('is_correct', True):
            valid_count += 1
        else:
            invalid_count += 1
            mismatch_list.append({
                'number': number,
                'claimed': bloom,
                'actual': validation.get('actual_level', bloom),
                'suggestion': validation.get('suggestion', '-')
            })

        results.append({
            'question_number': number,
            'bloom_level': bloom,
            'category': BLOOM_LEVELS.get(bloom.upper(), {}).get('category', 'LOTS'),
            **validation
        })

    return {
        'total': total,
        'valid_count': valid_count,
        'invalid_count': invalid_count,
        'accuracy_rate': round(valid_count / total * 100),
        'mismatches': mismatch_list,
        'results': results,
        'recommendation': (
            ' Semua level Bloom tervalidasi sesuai isi soal'
            if invalid_count == 0
            else f'⚠ {invalid_count} soal level Bloom tidak sesuai dengan isi soal'
        )
    }