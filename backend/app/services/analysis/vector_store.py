# backend/app/services/analysis/vector_store.py
"""
Vector Database menggunakan ChromaDB

2 collection:
    1. soal_collection  — embedding SOAL (existing, tidak berubah)
                          → deteksi duplikat soal antar sesi
    2. materi_collection — embedding CHUNK MATERI (baru)
                          → RAG: similarity search saat generate soal
"""
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
import uuid
import os

# Path penyimpanan ChromaDB
CHROMA_PATH = os.path.join(os.path.dirname(__file__), '../../../../chroma_db')

# Singleton model dan client
_model = None
_client = None
_collection = None
_materi_collection = None   # ← collection baru untuk materi


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        print("Loading sentence transformer model for ChromaDB...")
        _model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        print("Model loaded!")
    return _model


def get_client() -> chromadb.Client:
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=CHROMA_PATH,
            settings=Settings(anonymized_telemetry=False)
        )
    return _client


def get_collection(collection_name: str = 'soal_collection'):
    global _collection
    if _collection is None:
        client = get_client()
        _collection = client.get_or_create_collection(
            name=collection_name,
            metadata={'hnsw:space': 'cosine'}
        )
    return _collection


# ── Materi Collection (RAG) ───────────────────────────────────────────────────

def get_materi_collection():
    """Collection khusus untuk chunk materi buku — dipakai untuk RAG."""
    global _materi_collection
    if _materi_collection is None:
        client = get_client()
        _materi_collection = client.get_or_create_collection(
            name='materi_collection',
            metadata={'hnsw:space': 'cosine'}
        )
    return _materi_collection


def store_material_chunks(
    chunks: List[str],
    session_id: str,
    subject: str = '',
    level: str = '',
    grade: str = '',
) -> Dict[str, Any]:
    """
    Simpan embedding chunk materi ke ChromaDB materi_collection.
    Dipanggil saat generate soal — sebelum similarity search.

    Args:
        chunks     : list chunk teks dari materi buku
        session_id : ID unik per request generate soal
        subject    : mata pelajaran
        level      : jenjang pendidikan
        grade      : kelas
    """
    if not chunks:
        return {'stored': 0, 'status': 'empty'}

    collection = get_materi_collection()
    model = get_model()

    texts = []
    ids = []
    metadatas = []

    for i, chunk in enumerate(chunks):
        if not chunk.strip():
            continue
        chunk_id = f"{session_id}_chunk_{i}"
        texts.append(chunk)
        ids.append(chunk_id)
        metadatas.append({
            'chunk_index': i,
            'session_id': session_id,
            'subject': subject,
            'level': level,
            'grade': grade,
            'preview': chunk[:100],
        })

    if not texts:
        return {'stored': 0, 'status': 'no valid chunks'}

    # Encode semua chunk sekaligus
    embeddings = model.encode(texts, convert_to_tensor=False).tolist()

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    return {
        'stored': len(texts),
        'session_id': session_id,
        'status': f'✅ {len(texts)} chunk materi disimpan ke vector store',
    }


def search_relevant_chunks(
    query: str,
    session_id: str,
    n_results: int = 1,
) -> List[str]:
    """
    RAG: cari chunk materi paling relevan untuk query tertentu.

    Args:
        query      : query berisi level Bloom + mata pelajaran + topik
                     contoh: "C4 Biologi - analisis sel tumbuhan"
        session_id : hanya cari di chunk dari session ini
        n_results  : jumlah chunk yang dikembalikan (default 1)

    Returns:
        List chunk text yang paling relevan, diurutkan dari paling relevan
    """
    collection = get_materi_collection()

    if collection.count() == 0:
        return []

    model = get_model()
    query_embedding = model.encode([query], convert_to_tensor=False).tolist()[0]

    try:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, collection.count()),
            where={'session_id': session_id},
            include=['documents', 'distances'],
        )

        if results['documents'] and results['documents'][0]:
            return results['documents'][0]
        return []

    except Exception as e:
        print(f"[search_relevant_chunks] Error: {e}")
        return []


def clear_material_session(session_id: str) -> Dict[str, Any]:
    """Hapus chunk materi untuk session tertentu setelah selesai generate."""
    try:
        collection = get_materi_collection()
        results = collection.get(where={'session_id': session_id})
        if results['ids']:
            collection.delete(ids=results['ids'])
            return {'deleted': len(results['ids']), 'session_id': session_id}
        return {'deleted': 0, 'message': 'Session tidak ditemukan'}
    except Exception as e:
        return {'error': str(e)}


# ── Soal Collection (existing, tidak berubah) ─────────────────────────────────

def embed_texts(texts: List[str]) -> List[List[float]]:
    """Encode teks menjadi vector embedding"""
    model = get_model()
    embeddings = model.encode(texts, convert_to_tensor=False)
    return embeddings.tolist()


def store_questions(
    questions: List[Any],
    subject: str = '',
    education_level: str = '',
    grade: str = '',
    session_id: str = ''
) -> Dict[str, Any]:
    """
    Simpan embedding soal ke ChromaDB
    Dipakai setelah generate soal agar bisa dicari nanti
    """
    if not questions:
        return {'stored': 0, 'status': 'empty'}

    collection = get_collection()

    texts = []
    ids = []
    metadatas = []

    sid = session_id or str(uuid.uuid4())

    for q in questions:
        text = q.text if hasattr(q, 'text') else q.get('text', '')
        qid = q.id if hasattr(q, 'id') else q.get('id', str(uuid.uuid4()))
        bloom = q.bloom_level if hasattr(q, 'bloom_level') else q.get('bloom_level', 'C3')
        difficulty = q.difficulty if hasattr(q, 'difficulty') else q.get('difficulty', 'Sedang')
        number = q.number if hasattr(q, 'number') else q.get('number', 0)

        texts.append(text)
        ids.append(f"{sid}_{qid}")
        metadatas.append({
            'question_id': str(qid),
            'number': number,
            'bloom_level': bloom,
            'difficulty': difficulty,
            'subject': subject,
            'education_level': education_level,
            'grade': grade,
            'session_id': sid,
            'text_preview': text[:100]
        })

    embeddings = embed_texts(texts)

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas
    )

    return {
        'stored': len(texts),
        'session_id': sid,
        'status': '✅ Soal berhasil disimpan ke vector database'
    }


def search_similar_questions(
    query_text: str,
    n_results: int = 5,
    filter_level: Optional[str] = None,
    filter_bloom: Optional[str] = None,
    exclude_session: Optional[str] = None
) -> Dict[str, Any]:
    """
    Cari soal serupa dari history menggunakan similarity search
    """
    collection = get_collection()

    if collection.count() == 0:
        return {
            'query': query_text,
            'results': [],
            'total_in_db': 0,
            'message': 'Vector database masih kosong, generate soal dulu'
        }

    where = {}
    if filter_level:
        where['education_level'] = filter_level
    if filter_bloom:
        where['bloom_level'] = filter_bloom

    query_embedding = embed_texts([query_text])[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, collection.count()),
        where=where if where else None,
        include=['documents', 'metadatas', 'distances']
    )

    formatted = []
    if results['documents'] and results['documents'][0]:
        for i, doc in enumerate(results['documents'][0]):
            meta = results['metadatas'][0][i]
            distance = results['distances'][0][i]
            similarity = round((1 - distance) * 100, 1)

            if exclude_session and meta.get('session_id') == exclude_session:
                continue

            formatted.append({
                'text': doc,
                'text_preview': meta.get('text_preview', doc[:100]),
                'bloom_level': meta.get('bloom_level'),
                'difficulty': meta.get('difficulty'),
                'subject': meta.get('subject'),
                'education_level': meta.get('education_level'),
                'grade': meta.get('grade'),
                'similarity_score': similarity,
                'session_id': meta.get('session_id'),
            })

    return {
        'query': query_text[:100],
        'results': formatted,
        'total_in_db': collection.count(),
        'message': f'Ditemukan {len(formatted)} soal serupa dari history'
    }


def search_duplicates_from_history(
    questions: List[Any],
    threshold: float = 0.85,
    exclude_session: Optional[str] = None
) -> Dict[str, Any]:
    """
    Cek apakah soal baru mirip dengan soal yang sudah ada di history
    """
    collection = get_collection()

    if collection.count() == 0:
        return {
            'total_checked': len(questions),
            'duplicates_with_history': [],
            'message': 'Vector database kosong, tidak ada history untuk dibandingkan'
        }

    duplicates = []
    for q in questions:
        text = q.text if hasattr(q, 'text') else q.get('text', '')
        number = q.number if hasattr(q, 'number') else q.get('number', 0)

        result = search_similar_questions(
            query_text=text,
            n_results=3,
            exclude_session=exclude_session
        )

        for r in result['results']:
            if r['similarity_score'] / 100 >= threshold:
                duplicates.append({
                    'new_question_number': number,
                    'new_question_preview': text[:80],
                    'similar_from_history': r['text_preview'],
                    'similarity_score': r['similarity_score'],
                    'history_subject': r['subject'],
                    'history_level': r['education_level'],
                    'history_grade': r['grade'],
                })

    return {
        'total_checked': len(questions),
        'duplicates_with_history': duplicates,
        'duplicate_count': len(duplicates),
        'recommendation': (
            f'⚠ {len(duplicates)} soal mirip dengan soal dari history sebelumnya'
            if duplicates
            else '✅ Semua soal unik, tidak ada duplikat dengan history'
        )
    }


def get_collection_stats() -> Dict[str, Any]:
    """Statistik vector database"""
    try:
        collection = get_collection()
        materi_col = get_materi_collection()
        total = collection.count()
        total_materi = materi_col.count()
        return {
            'total_questions': total,
            'total_material_chunks': total_materi,
            'collection_name': 'soal_collection',
            'storage_path': CHROMA_PATH,
            'status': '✅ ChromaDB aktif' if total >= 0 else '⚠ ChromaDB error'
        }
    except Exception as e:
        return {
            'total_questions': 0,
            'status': f'⚠ ChromaDB error: {str(e)}'
        }


def clear_collection(session_id: Optional[str] = None) -> Dict[str, Any]:
    """Hapus soal dari collection (opsional per session)"""
    try:
        collection = get_collection()
        if session_id:
            results = collection.get(where={'session_id': session_id})
            if results['ids']:
                collection.delete(ids=results['ids'])
                return {'deleted': len(results['ids']), 'session_id': session_id}
            return {'deleted': 0, 'message': 'Session tidak ditemukan'}
        else:
            client = get_client()
            client.delete_collection('soal_collection')
            global _collection
            _collection = None
            return {'deleted': 'all', 'status': '✅ Collection dihapus'}
    except Exception as e:
        return {'error': str(e)}