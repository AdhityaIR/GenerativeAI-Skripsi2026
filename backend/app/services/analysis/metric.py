# backend/app/services/analysis/metric.py
"""
Implementasi manual BLEU-4 dan ROUGE-L berdasarkan rumus dari paper asli:

BLEU-4:
    Papineni, K., Roukos, S., Ward, T., & Zhu, W. J. (2002).
    BLEU: a method for automatic evaluation of machine translation.
    In Proceedings of the 40th Annual Meeting of the Association
    for Computational Linguistics (ACL), pp. 311–318.
    https://aclanthology.org/P02-1040.pdf

ROUGE-L:
    Lin, C. Y. (2004).
    ROUGE: A package for automatic evaluation of summaries.
    In Proceedings of the Workshop on Text Summarization Branches Out
    (ACL 2004 Workshop), Barcelona, Spain, pp. 74–81.
    https://aclanthology.org/W04-1013.pdf
"""

import math
import re
from collections import Counter
from typing import List, Tuple, Dict, Any


# ─────────────────────────────────────────────────────────────────────────────
# Utility
# ─────────────────────────────────────────────────────────────────────────────

def _tokenize(text: str) -> List[str]:
    """
    Tokenisasi sederhana: lowercase + split by whitespace + hapus tanda baca.
    Digunakan konsisten untuk candidate dan reference.
    """
    text = text.lower().strip()
    text = re.sub(r'[^\w\s]', ' ', text)
    tokens = text.split()
    return [t for t in tokens if t]


def _get_ngrams(tokens: List[str], n: int) -> Counter:
    """
    Ekstrak semua n-gram dari list token.
    Mengembalikan Counter {ngram_tuple: count}.
    """
    ngrams = [tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]
    return Counter(ngrams)


# ─────────────────────────────────────────────────────────────────────────────
# BLEU-4
# Sumber: Papineni et al. (2002), Section 2.1–2.3
# ─────────────────────────────────────────────────────────────────────────────

def _modified_precision(candidate_tokens: List[str],
                        reference_tokens: List[str],
                        n: int) -> Tuple[int, int]:
    """
    Modified n-gram precision dengan clipping.
    Papineni et al. (2002), Section 2.1:
      pₙ = Σ Countclip(n-gram) / Σ Count(n-gram_candidate)

    Clipping: setiap n-gram candidate di-clip pada jumlah maksimum
    kemunculannya di reference (mencegah skor inflasi).

    Returns:
        (numerator, denominator) untuk agregasi corpus-level.
    """
    candidate_ngrams = _get_ngrams(candidate_tokens, n)
    reference_ngrams = _get_ngrams(reference_tokens, n)

    # Clipped count: min(count_candidate, count_reference)
    clipped_count = 0
    for ngram, count in candidate_ngrams.items():
        clipped_count += min(count, reference_ngrams.get(ngram, 0))

    total_candidate = max(len(candidate_tokens) - n + 1, 0)
    return clipped_count, total_candidate


def _brevity_penalty(candidate_len: int, reference_len: int) -> float:
    """
    Brevity Penalty (BP).
    Papineni et al. (2002), Section 2.3:
      BP = 1              jika c > r
      BP = exp(1 - r/c)   jika c ≤ r

    BP mencegah candidate yang sangat pendek mendapat skor tinggi
    secara tidak wajar (sebagai proxy recall).

    Args:
        candidate_len: panjang (jumlah token) candidate.
        reference_len:  panjang (jumlah token) reference terdekat.
    """
    if candidate_len == 0:
        return 0.0
    if candidate_len > reference_len:
        return 1.0
    return math.exp(1 - reference_len / candidate_len)


def compute_bleu4(candidate: str, reference: str) -> Dict[str, Any]:
    """
    Hitung BLEU-4 sentence-level.

    Rumus akhir (Papineni et al., 2002, Equation 2):
        BLEU = BP × exp( Σ wₙ × log pₙ )   untuk n = 1..4
        wₙ = 0.25 (uniform weight, sesuai rekomendasi paper)

    Smoothing: tambahkan epsilon kecil pada pₙ = 0 untuk menghindari
    log(0) → −∞. Teknik ini konsisten dengan implementasi NLTK
    (Chen & Cherry, 2014, smoothing method 1).

    Args:
        candidate : teks soal yang digenerate (hipotesis).
        reference : teks materi sumber (referensi).

    Returns:
        Dict berisi skor BLEU-4 dan komponen breakdown.
    """
    cand_tokens = _tokenize(candidate)
    ref_tokens  = _tokenize(reference)

    if not cand_tokens or not ref_tokens:
        return {
            'bleu4_score': 0.0,
            'brevity_penalty': 0.0,
            'precisions': [0.0, 0.0, 0.0, 0.0],
            'candidate_length': len(cand_tokens),
            'reference_length': len(ref_tokens),
        }

    # Hitung modified precision untuk n = 1, 2, 3, 4
    precisions = []
    EPSILON = 1e-10  # smoothing untuk menghindari log(0)
    for n in range(1, 5):
        num, den = _modified_precision(cand_tokens, ref_tokens, n)
        if den == 0:
            pn = 0.0
        else:
            pn = num / den
        precisions.append(pn)

    # Brevity Penalty
    bp = _brevity_penalty(len(cand_tokens), len(ref_tokens))

    # Weighted geometric mean dengan uniform weight wₙ = 0.25
    # BLEU = BP × exp( Σ 0.25 × log(pₙ) )
    log_avg = sum(
        0.25 * math.log(p + EPSILON) for p in precisions
    )
    bleu4 = bp * math.exp(log_avg)
    bleu4 = max(0.0, min(1.0, bleu4))  # clamp [0, 1]

    return {
        'bleu4_score': round(bleu4, 6),
        'bleu4_percent': round(bleu4 * 100, 2),
        'brevity_penalty': round(bp, 4),
        'precisions': {
            'p1': round(precisions[0], 4),
            'p2': round(precisions[1], 4),
            'p3': round(precisions[2], 4),
            'p4': round(precisions[3], 4),
        },
        'candidate_length': len(cand_tokens),
        'reference_length': len(ref_tokens),
        'source': 'Papineni et al. (2002), ACL',
    }


# ─────────────────────────────────────────────────────────────────────────────
# ROUGE-L
# Sumber: Lin (2004), Section 3
# ─────────────────────────────────────────────────────────────────────────────

def _lcs_length(x: List[str], y: List[str]) -> int:
    """
    Panjang Longest Common Subsequence (LCS) antara dua list token.
    Menggunakan dynamic programming standar O(|x| × |y|).

    Lin (2004), Section 3:
        LCS(X, Y) = panjang subsequence terpanjang yang muncul
        pada X dan Y dalam urutan yang sama (tidak harus berurutan).
    """
    m, n = len(x), len(y)
    # dp[i][j] = panjang LCS dari x[:i] dan y[:j]
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if x[i - 1] == y[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]


def compute_rouge_l(candidate: str, reference: str,
                    beta: float = 1.0) -> Dict[str, Any]:
    """
    Hitung ROUGE-L sentence-level.

    Rumus (Lin, 2004, Equations 1–4):
        Rₗₒₛ = LCS(X, Y) / |X|        ← recall
        Pₗₒₛ = LCS(X, Y) / |Y|        ← precision
        Fₗₒₛ = (1 + β²) × Pₗₒₛ × Rₗₒₛ / (β² × Pₗₒₛ + Rₗₒₛ)

    Keterangan:
        X = reference tokens (|X| = panjang reference)
        Y = candidate tokens  (|Y| = panjang candidate)
        β = parameter yang mengontrol bobot recall vs precision.
            β = 1.0 → F1 standar (harmonic mean)
            β → ∞  → hanya recall (digunakan di DUC evaluation)
        Default β = 1.0 untuk evaluasi soal (seimbang antara
        precision dan recall sesuai konteks item review).

    Args:
        candidate : teks soal yang digenerate.
        reference : teks materi sumber.
        beta      : bobot β, default 1.0.

    Returns:
        Dict berisi skor ROUGE-L dan komponen breakdown.
    """
    cand_tokens = _tokenize(candidate)
    ref_tokens  = _tokenize(reference)

    if not cand_tokens or not ref_tokens:
        return {
            'rouge_l_score': 0.0,
            'rouge_l_recall': 0.0,
            'rouge_l_precision': 0.0,
            'lcs_length': 0,
            'candidate_length': len(cand_tokens),
            'reference_length': len(ref_tokens),
        }

    lcs_len = _lcs_length(cand_tokens, ref_tokens)

    # Recall: LCS / |X| (reference)
    r_lcs = lcs_len / len(ref_tokens)

    # Precision: LCS / |Y| (candidate)
    p_lcs = lcs_len / len(cand_tokens)

    # F-measure dengan β
    # Lin (2004), Equation 4:
    # Fₗₒₛ = (1+β²) × Rₗₒₛ × Pₗₒₛ / (β² × Pₗₒₛ + Rₗₒₛ)
    denom = (beta ** 2) * p_lcs + r_lcs
    if denom == 0:
        f_lcs = 0.0
    else:
        f_lcs = (1 + beta ** 2) * p_lcs * r_lcs / denom

    f_lcs = max(0.0, min(1.0, f_lcs))  # clamp [0, 1]

    return {
        'rouge_l_score': round(f_lcs, 6),
        'rouge_l_percent': round(f_lcs * 100, 2),
        'rouge_l_recall': round(r_lcs, 4),
        'rouge_l_precision': round(p_lcs, 4),
        'lcs_length': lcs_len,
        'candidate_length': len(cand_tokens),
        'reference_length': len(ref_tokens),
        'beta': beta,
        'source': 'Lin, C.Y. (2004), ACL Workshop',
    }


# ─────────────────────────────────────────────────────────────────────────────
# Evaluasi gabungan BLEU-4 + ROUGE-L
# ─────────────────────────────────────────────────────────────────────────────

def evaluate_question_metrics(
    question_text: str,
    reference_material: str,
    question_number: int = 0,
) -> Dict[str, Any]:
    """
    Evaluasi satu soal menggunakan BLEU-4 dan ROUGE-L terhadap materi sumber.

    Konteks penggunaan di sistem EduAssist:
        - candidate = teks soal yang digenerate AI
        - reference = chunk materi yang digunakan saat generate soal tersebut
        Soal yang bagus diharapkan mengandung istilah/konsep dari materi
        sehingga memiliki n-gram overlap (BLEU-4) dan LCS (ROUGE-L) yang cukup.

    Interpretasi skor (adaptasi dari Papineni et al. & Lin):
        BLEU-4  ≥ 0.10 : soal cukup spesifik terhadap materi
        BLEU-4  ≥ 0.20 : soal sangat terkait materi
        ROUGE-L ≥ 0.15 : struktur urutan kata soal mencerminkan materi
        ROUGE-L ≥ 0.30 : kesesuaian konten tinggi

    Args:
        question_text       : teks soal.
        reference_material  : teks materi sumber (chunk).
        question_number     : nomor soal (untuk logging).

    Returns:
        Dict lengkap hasil BLEU-4, ROUGE-L, dan interpretasi.
    """
    bleu_result   = compute_bleu4(question_text, reference_material)
    rouge_result  = compute_rouge_l(question_text, reference_material)

    bleu4  = bleu_result['bleu4_score']
    rougel = rouge_result['rouge_l_score']

    # Interpretasi kesesuaian soal terhadap materi
    if bleu4 >= 0.20 and rougel >= 0.30:
        relevance_level = 'Tinggi'
        relevance_note  = 'Soal sangat spesifik dan relevan terhadap materi sumber'
    elif bleu4 >= 0.10 and rougel >= 0.15:
        relevance_level = 'Sedang'
        relevance_note  = 'Soal cukup relevan dengan materi sumber'
    else:
        relevance_level = 'Rendah'
        relevance_note  = 'Soal kurang spesifik terhadap materi sumber'

    # Skor gabungan (rata-rata BLEU-4 dan ROUGE-L)
    combined_score = round((bleu4 + rougel) / 2, 6)

    return {
        'question_number': question_number,
        'question_preview': question_text[:80] + '...' if len(question_text) > 80 else question_text,
        'bleu4': bleu_result,
        'rouge_l': rouge_result,
        'combined_score': combined_score,
        'combined_percent': round(combined_score * 100, 2),
        'relevance_level': relevance_level,
        'relevance_note': relevance_note,
        'references': {
            'bleu': 'Papineni et al. (2002). BLEU: A Method for Automatic Evaluation of Machine Translation. ACL 2002.',
            'rouge': 'Lin, C.Y. (2004). ROUGE: A Package for Automatic Evaluation of Summaries. ACL Workshop 2004.',
        }
    }


def evaluate_batch_metrics(
    questions: List[Any],
    material_content: str,
) -> Dict[str, Any]:
    """
    Evaluasi batch soal menggunakan BLEU-4 dan ROUGE-L.

    Untuk setiap soal, referensinya adalah seluruh materi (bukan per-chunk)
    karena pada tahap analisis kita tidak tahu chunk mana yang dipakai.

    Args:
        questions        : list soal (dict atau object dengan attr 'text', 'number').
        material_content : seluruh teks materi yang diupload.

    Returns:
        Dict hasil evaluasi per soal + statistik agregat.
    """
    if not questions or not material_content.strip():
        return {
            'total': 0,
            'results': [],
            'avg_bleu4': 0.0,
            'avg_rouge_l': 0.0,
            'avg_combined': 0.0,
            'message': 'Tidak ada soal atau materi untuk dievaluasi',
        }

    results = []
    bleu_scores   = []
    rouge_scores  = []

    for q in questions:
        text   = q.text   if hasattr(q, 'text')   else q.get('text', '')
        number = q.number if hasattr(q, 'number') else q.get('number', 0)

        if not text.strip():
            continue

        result = evaluate_question_metrics(
            question_text=text,
            reference_material=material_content,
            question_number=number,
        )
        results.append(result)
        bleu_scores.append(result['bleu4']['bleu4_score'])
        rouge_scores.append(result['rouge_l']['rouge_l_score'])

    if not results:
        return {
            'total': 0,
            'results': [],
            'avg_bleu4': 0.0,
            'avg_rouge_l': 0.0,
            'avg_combined': 0.0,
            'message': 'Tidak ada soal valid untuk dievaluasi',
        }

    avg_bleu4    = round(sum(bleu_scores)  / len(bleu_scores),  6)
    avg_rouge_l  = round(sum(rouge_scores) / len(rouge_scores), 6)
    avg_combined = round((avg_bleu4 + avg_rouge_l) / 2, 6)

    # Distribusi relevance level
    dist = {'Tinggi': 0, 'Sedang': 0, 'Rendah': 0}
    for r in results:
        dist[r['relevance_level']] += 1

    return {
        'total': len(results),
        'results': results,
        'avg_bleu4': avg_bleu4,
        'avg_bleu4_percent': round(avg_bleu4 * 100, 2),
        'avg_rouge_l': avg_rouge_l,
        'avg_rouge_l_percent': round(avg_rouge_l * 100, 2),
        'avg_combined': avg_combined,
        'avg_combined_percent': round(avg_combined * 100, 2),
        'relevance_distribution': dist,
        'overall_assessment': (
            'Soal sangat relevan dengan materi'  if avg_combined >= 0.25 else
            'Soal cukup relevan dengan materi'   if avg_combined >= 0.12 else
            'Soal kurang relevan dengan materi'
        ),
        'references': {
            'bleu': 'Papineni et al. (2002). BLEU: A Method for Automatic Evaluation of Machine Translation. ACL 2002.',
            'rouge': 'Lin, C.Y. (2004). ROUGE: A Package for Automatic Evaluation of Summaries. ACL Workshop 2004.',
        }
    }