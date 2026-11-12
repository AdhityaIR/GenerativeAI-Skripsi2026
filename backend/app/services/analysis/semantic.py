# backend/app/services/analysis/semantic.py
"""
Evaluasi Semantik Soal menggunakan Sentence Transformers + ChromaDB
- Relevansi soal vs materi (cosine similarity dengan sentence-level max pooling)
- Deteksi duplikat antar soal
- Deteksi duplikat dengan history soal sebelumnya (ChromaDB)

Fix:
    Sebelumnya soal (pendek) dibandingkan langsung vs seluruh materi (panjang)
    → cosine similarity selalu rendah karena embedding tidak sebanding.

    Sekarang menggunakan sentence-level max pooling:
    materi dipecah jadi kalimat-kalimat, soal dibandingkan vs tiap kalimat,
    diambil skor tertinggi. Ini teknik standar untuk short-text vs long-document
    similarity (Reimers & Gurevych, 2019 — Sentence-BERT).
"""
import re
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer, util
from .vector_store import (
    store_questions,
    search_duplicates_from_history,
    get_collection_stats
)

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        print("Loading sentence transformer model...")
        _model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        print("Model loaded!")
    return _model


def compute_similarity(text1: str, text2: str) -> float:
    """Cosine similarity langsung antara dua teks (untuk teks pendek vs pendek)."""
    model = get_model()
    embeddings = model.encode([text1, text2], convert_to_tensor=True)
    return round(float(util.cos_sim(embeddings[0], embeddings[1]).item()), 4)


def _split_into_sentences(text: str) -> List[str]:
    """
    Pecah teks panjang menjadi kalimat-kalimat.
    Digunakan untuk sentence-level max pooling saat membandingkan
    soal pendek vs materi buku yang panjang.
    """
    # Split berdasarkan tanda baca kalimat
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    # Filter kalimat yang terlalu pendek (< 10 karakter) — biasanya header/noise
    sentences = [s.strip() for s in sentences if len(s.strip()) >= 10]
    return sentences if sentences else [text]


def evaluate_question_relevance(
    question_text: str,
    material_content: str,
    chunk_size: int = 50,       # jumlah kalimat per chunk untuk efisiensi
) -> Dict[str, Any]:
    """
    Evaluasi relevansi semantik soal terhadap materi menggunakan
    sentence-level max pooling.

    Teknik:
        1. Materi dipecah jadi kalimat-kalimat
        2. Soal di-encode sekali
        3. Setiap kalimat materi di-encode
        4. Ambil skor cosine similarity tertinggi (max pooling)
        5. Skor akhir = max similarity antara soal dan kalimat terbaik di materi

    Ini jauh lebih akurat daripada membandingkan soal pendek vs
    seluruh teks materi sekaligus.

    Threshold disesuaikan untuk konteks soal vs buku pelajaran:
        ≥ 0.45 → Tinggi   (soal sangat relevan dengan materi)
        ≥ 0.28 → Sedang   (soal cukup relevan)
        < 0.28 → Rendah   (soal kurang relevan)
    """
    if not material_content.strip():
        return {
            'relevance_score': 0.0,
            'relevance_level': 'Tidak Diketahui',
            'status': 'ℹ Materi tidak tersedia untuk evaluasi relevansi'
        }

    model = get_model()

    # Encode soal
    question_embedding = model.encode(question_text, convert_to_tensor=True)

    # Pecah materi jadi kalimat
    sentences = _split_into_sentences(material_content)

    # Proses per chunk untuk efisiensi memori
    max_score = 0.0
    best_sentence = ''

    for i in range(0, len(sentences), chunk_size):
        chunk = sentences[i:i + chunk_size]
        if not chunk:
            continue
        chunk_embeddings = model.encode(chunk, convert_to_tensor=True)
        # Hitung cosine similarity soal vs tiap kalimat dalam chunk
        scores = util.cos_sim(question_embedding, chunk_embeddings)[0]
        chunk_max_idx = int(scores.argmax())
        chunk_max_score = float(scores[chunk_max_idx].item())

        if chunk_max_score > max_score:
            max_score = chunk_max_score
            best_sentence = chunk[chunk_max_idx]

    score = round(max_score, 4)

    # Threshold disesuaikan untuk soal vs buku pelajaran
    if score >= 0.45:
        level = 'Tinggi'
        status = ' Soal sangat relevan dengan materi'
    elif score >= 0.28:
        level = 'Sedang'
        status = '⚠ Soal cukup relevan dengan materi'
    else:
        level = 'Rendah'
        status = '⚠ Soal kurang relevan dengan materi'

    return {
        'relevance_score': score,
        'relevance_level': level,
        'status': status,
        'best_matching_sentence': best_sentence[:120] + '...' if len(best_sentence) > 120 else best_sentence,
    }


def detect_duplicate_questions(questions: List[Any]) -> Dict[str, Any]:
    """Deteksi soal duplikat antar soal dalam batch (dalam session)."""
    if len(questions) < 2:
        return {
            'total_pairs_checked': 0,
            'duplicates_found': [],
            'duplicate_count': 0,
            'unique_count': len(questions),
            'recommendation': ' Tidak cukup soal untuk cek duplikat'
        }

    model = get_model()
    texts = [q.text if hasattr(q, 'text') else q.get('text', '') for q in questions]
    numbers = [q.number if hasattr(q, 'number') else q.get('number', i + 1) for i, q in enumerate(questions)]

    embeddings = model.encode(texts, convert_to_tensor=True)

    duplicates = []
    total_pairs = 0

    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            total_pairs += 1
            score = util.cos_sim(embeddings[i], embeddings[j]).item()
            if score >= 0.85:
                duplicates.append({
                    'question_1': numbers[i],
                    'question_2': numbers[j],
                    'similarity_score': round(float(score), 4),
                    'level': 'Duplikat' if score >= 0.95 else 'Sangat Mirip'
                })

    return {
        'total_pairs_checked': total_pairs,
        'duplicates_found': duplicates,
        'duplicate_count': len(duplicates),
        'unique_count': len(questions) - len(duplicates),
        'recommendation': (
            ' Tidak ada soal yang duplikat'
            if not duplicates
            else f'⚠ {len(duplicates)} pasang soal terdeteksi mirip/duplikat'
        )
    }


def evaluate_batch_semantic(
    questions: List[Any],
    material_content: str = '',
    session_id: str = '',
    auto_store: bool = True
) -> Dict[str, Any]:
    """
    Evaluasi semantik lengkap:
    1. Relevansi soal vs materi (sentence-level max pooling)
    2. Deteksi duplikat dalam session
    3. Deteksi duplikat dengan history (ChromaDB)
    4. Simpan embedding ke ChromaDB untuk history
    """
    if not questions:
        return {
            'total': 0,
            'avg_relevance_score': 0,
            'relevance_distribution': {},
            'duplicate_analysis': {},
            'history_duplicate_analysis': {},
            'vector_db_stats': get_collection_stats(),
            'results': [],
            'recommendation': 'Tidak ada soal untuk dianalisis'
        }

    total = len(questions)
    results = []
    relevance_scores = []
    relevance_dist = {'Tinggi': 0, 'Sedang': 0, 'Rendah': 0}

    # 1. Relevansi per soal vs materi menggunakan sentence-level max pooling
    if material_content.strip():
        # Pre-compute kalimat materi sekali untuk efisiensi
        sentences = _split_into_sentences(material_content)
        model = get_model()
        # Encode semua kalimat materi sekaligus
        sentence_embeddings = model.encode(sentences, convert_to_tensor=True)

        for q in questions:
            text = q.text if hasattr(q, 'text') else q.get('text', '')
            number = q.number if hasattr(q, 'number') else q.get('number', 0)

            if not text.strip():
                continue

            # Encode soal
            q_embedding = model.encode(text, convert_to_tensor=True)

            # Hitung similarity vs semua kalimat materi, ambil max
            scores = util.cos_sim(q_embedding, sentence_embeddings)[0]
            max_idx = int(scores.argmax())
            max_score = round(float(scores[max_idx].item()), 4)
            best_sentence = sentences[max_idx] if sentences else ''

            # Tentukan level
            if max_score >= 0.45:
                level = 'Tinggi'
                status = ' Soal sangat relevan dengan materi'
            elif max_score >= 0.28:
                level = 'Sedang'
                status = '⚠ Soal cukup relevan dengan materi'
            else:
                level = 'Rendah'
                status = '⚠ Soal kurang relevan dengan materi'

            relevance_scores.append(max_score)
            relevance_dist[level] += 1
            results.append({
                'question_number': number,
                'question_preview': text[:80] + '...' if len(text) > 80 else text,
                'relevance_score': max_score,
                'relevance_level': level,
                'status': status,
                'best_matching_sentence': (
                    best_sentence[:120] + '...' if len(best_sentence) > 120 else best_sentence
                ),
            })

    avg_relevance = round(sum(relevance_scores) / len(relevance_scores), 4) if relevance_scores else 0

    # 2. Deteksi duplikat dalam session
    duplicate_analysis = detect_duplicate_questions(questions)

    # 3. Cek duplikat dengan history di ChromaDB
    history_duplicate_analysis = search_duplicates_from_history(
        questions,
        threshold=0.85,
        exclude_session=session_id
    )

    # 4. Simpan ke ChromaDB untuk history berikutnya
    store_result = {}
    if auto_store:
        q0 = questions[0]
        subject = q0.subject if hasattr(q0, 'subject') else q0.get('subject', '')
        level = q0.level if hasattr(q0, 'level') else q0.get('level', 'sma')
        grade = q0.grade if hasattr(q0, 'grade') else q0.get('grade', '10')
        store_result = store_questions(
            questions=questions,
            subject=subject,
            education_level=level,
            grade=grade,
            session_id=session_id
        )

    db_stats = get_collection_stats()

    return {
        'total': total,
        'avg_relevance_score': avg_relevance,
        'avg_relevance_percent': round(avg_relevance * 100, 1),
        'relevance_distribution': relevance_dist,
        'duplicate_analysis': duplicate_analysis,
        'history_duplicate_analysis': history_duplicate_analysis,
        'store_result': store_result,
        'vector_db_stats': db_stats,
        'results': results,
        'overall_status': (
            ' Soal semantik relevan dan tidak ada duplikat'
            if avg_relevance >= 0.35 and not duplicate_analysis['duplicates_found']
            else '⚠ Perlu peninjauan relevansi atau duplikasi soal'
        ),
        'recommendation': (
            ' Kualitas semantik soal sangat baik'
            if avg_relevance >= 0.45
            else '⚠ Beberapa soal kurang relevan dengan materi'
            if material_content.strip()
            else 'ℹ Upload materi untuk cek relevansi soal vs materi'
        )
    }