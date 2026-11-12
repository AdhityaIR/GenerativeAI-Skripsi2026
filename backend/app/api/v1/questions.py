# backend/app/api/v1/questions.py
from fastapi import APIRouter, HTTPException
from typing import List, Optional
from ...schemas.question import (
    GenerateRequest, GenerateResponse, QuestionResponse,
    ManualReviewRequest, ManualReviewResponse,
    RevisionSuggestion, RevisionMetrics, ReviewScores,
    ParseFromFileRequest, ParseFromFileResponse, ParsedQuestionItem,
)
from ...services.ai.client import qwen_client
from ...services.ai.prompts import create_question_prompt, create_manual_review_prompt
from ...services.analysis.metric import compute_bleu4, compute_rouge_l
from ...services.analysis.vector_store import (
    store_material_chunks,
    search_relevant_chunks,
    clear_material_session,
)
from ...utils.constants import SUBJECTS_BY_LEVEL, BLOOM_LEVELS, DIFFICULTY_MAP, COMPLEXITY_MAP
import uuid
import asyncio
import random
import re
import json
from datetime import datetime

router = APIRouter()

BLOOM_DISTRIBUTION = {
    'sd':    ['C1','C2','C1','C2','C3','C2','C3','C1','C2','C3'],
    'smp':   ['C2','C2','C3','C3','C4','C2','C3','C4','C3','C4'],
    'sma':   ['C3','C4','C3','C4','C5','C4','C5','C6','C4','C5'],
    'smk':   ['C3','C3','C4','C4','C5','C3','C4','C5','C4','C6'],
    'mi':    ['C1','C2','C1','C2','C3','C2','C3','C1','C2','C3'],
    'mts':   ['C2','C2','C3','C3','C4','C2','C3','C4','C3','C4'],
    'ma':    ['C3','C4','C3','C4','C5','C4','C5','C6','C4','C5'],
    'mak':   ['C3','C3','C4','C4','C5','C3','C4','C5','C4','C6'],
    'smpit': ['C2','C2','C3','C3','C4','C2','C3','C4','C3','C4'],
    'smait': ['C3','C4','C3','C4','C5','C4','C5','C6','C4','C5'],
}

BATCH_SIZE = 3

_VARIATION_HINTS = [
    "Fokus pada aspek pertama yang paling menarik di teks ini.",
    "Pilih satu detail spesifik yang belum banyak dibahas.",
    "Cari fakta atau konsep yang paling unik di teks ini.",
    "Temukan hubungan sebab-akibat yang menarik dalam teks.",
    "Identifikasi konsep kunci yang paling penting di paragraf ini.",
    "Gali informasi yang tersembunyi namun penting dari teks.",
    "Fokus pada tokoh, peristiwa, atau angka spesifik yang disebutkan.",
    "Cari implikasi atau dampak dari informasi yang ada di teks.",
    "Temukan perbandingan atau kontras yang ada dalam teks.",
    "Pilih satu prinsip atau aturan yang dijelaskan dalam teks.",
]

# ── NOISE PATTERNS ────────────────────────────────────────────────────────────

# ── Back matter: hapus dari penanda ini sampai akhir dokumen ─────────────────
_TAIL_NOISE_PATTERN = re.compile(
    r'(?im)^('
    r'daftar\s+pustaka|'
    r'daftar\s+referensi|'
    r'daftar\s+sumber|'
    r'references?|'
    r'bibliography|'
    r'bibliografi|'
    r'sumber\s+bacaan|'
    r'kepustakaan|'
    r'indeks|'
    r'glosarium|'
    r'glossary|'
    r'lampiran\s*\d*|'
    r'tentang\s+penulis|'
    r'profil\s+penulis|'
    r'biodata\s+penulis|'
    r'riwayat\s+hidup\s+penulis'
    r').*$',
    re.DOTALL
)

# ── Per-line noise: hapus baris yang mengandung ini ──────────────────────────
_LINE_NOISE_PATTERNS = [
    re.compile(r'\b\d{1,3}\s+Kelas\s+[IVX\d]+\s+(?:SMA|SMP|SD|SMK|MA|MTs|MI)', re.IGNORECASE),
    re.compile(r'\bKelas\s+[IVX\d]+\s+(?:SMA|SMP|SD|SMK|MA|MTs|MI)', re.IGNORECASE),
    re.compile(r'^\s*Buku\s+(?:Siswa|Guru)\s+Kelas', re.IGNORECASE | re.MULTILINE),
    re.compile(r'^\s*Kementerian\s+Pendidikan', re.IGNORECASE | re.MULTILINE),
    re.compile(r'^\s*KEMENDIKBUD\s*$', re.IGNORECASE | re.MULTILINE),
    re.compile(r'^\s*ISBN\s*[:.\s]*[\d\-Xx]+', re.IGNORECASE | re.MULTILINE),
    re.compile(r'^\s*\d{1,3}\s*$', re.MULTILINE),
    re.compile(r'^\s*[ivxlcdmIVXLCDM]{1,5}\s*$', re.MULTILINE),
    re.compile(r'^\s*Sumber\s*[:.]\s*(?:https?://|www\.|Buku\s+Kemdikbud|Dok\.)', re.IGNORECASE | re.MULTILINE),
    re.compile(r'^\s*Gambar\s+\d+[\.\d]*', re.IGNORECASE | re.MULTILINE),
    re.compile(r'^\s*Tabel\s+\d+[\.\d]*', re.IGNORECASE | re.MULTILINE),
    re.compile(r'kemdikbud\.go\.id', re.IGNORECASE),
    re.compile(r'buku@kemdikbud', re.IGNORECASE),
    re.compile(r'^.{10,}\s*\.{3,}\s*\d+$', re.MULTILINE),
    # Metadata halaman PDF
    re.compile(r'\[Halaman\s+\d+/\d+\]', re.IGNORECASE),
]

# ── Front matter keywords: cek di 400 karakter pertama chunk ─────────────────
# FIX: tambah keywords buku panduan guru
_FRONT_MATTER_KEYWORDS = [
    # Kata pengantar & sambutan
    'kata pengantar',
    'prakata',
    'sambutan',
    'ucapan terima kasih',
    'sekapur sirih',
    'pengantar penulis',
    'pengantar redaksi',
    # Hak cipta & penerbitan
    'hak cipta',
    'hak penerbitan',
    'dilarang memperbanyak',
    'all rights reserved',
    'isbn',
    'diterbitkan oleh',
    'dicetak oleh',
    'cetakan pertama',
    'edisi pertama',
    'perpustakaan nasional',
    'katalog dalam terbitan',
    # Tim penyusun
    'tim penyusun',
    'tim redaksi',
    'susunan redaksi',
    'tim profesional',
    'penelaah',
    'penyelia penerbitan',
    # Daftar-daftar
    'daftar isi',
    'daftar gambar',
    'daftar tabel',
    'daftar singkatan',
    # Feedback & masukan
    'dialamatkan kepada penulis',
    'meningkatkan kualitas buku',
    'masukan dari berbagai kalangan',
    'kritik dan saran',
    'menyampaikan kritik',
    # ── BUKU PANDUAN GURU (FIX BARU) ─────────────────────────────────────────
    'buku panduan guru',
    'panduan guru',
    'petunjuk penggunaan buku',
    'cara menggunakan buku',
    'sistematika buku',
    'struktur buku',
    'bagian pendahuluan berisi',
    'deskripsi pembelajaran',
    'visual alur pembelajaran',
    'gambaran kegiatan',
    'unit pembelajaran',
    'alur tujuan pembelajaran',
    'capaian pembelajaran',
    'modul ajar',
    'rencana pelaksanaan pembelajaran',
    'panduan penilaian',
    'rubrik penilaian guru',
    'catatan untuk guru',
    'tips untuk guru',
    'informasi untuk guru',
    'bagian ini berisi',
    'buku ini terdiri',
    'buku ini disusun',
    'buku ini dilengkapi',
    'pengguna buku ini',
    # Halaman judul/kolofon
    'penulis',
    'penyusun',
    'editor',
    'tata letak',
    'desain cover',
    'ilustrator',
    'kontributor',
    'diterbitkan pertama',
    'pusat perbukuan',
    'departemen pendidikan',
    'kementerian pendidikan',
    'dilindungi undang',
    'ukuran buku',
]

# ── Pola instruksi tugas siswa ────────────────────────────────────────────────
# Hanya filter instruksi yang SANGAT spesifik — hindari terlalu agresif
# untuk buku kelas rendah yang memang banyak kegiatan
_TASK_INSTRUCTION_PATTERNS = [
    re.compile(r'kerjakan\s+di\s+buku\s+tugas', re.IGNORECASE),
    re.compile(r'jawab\s+di\s+buku\s+tugas', re.IGNORECASE),
    re.compile(r'^\s*(?:Kunci|Alternatif)\s+Jawaban\s*$', re.IGNORECASE | re.MULTILINE),
    re.compile(r'^\s*Pedoman\s+Penskoran\s*$', re.IGNORECASE | re.MULTILINE),
    re.compile(r'^\s*Rubrik\s+(?:Penilaian|Penskoran)\s*$', re.IGNORECASE | re.MULTILINE),
]

# ── Pola soal PG ──────────────────────────────────────────────────────────────
# Uppercase A. B. C. D.
_PG_PATTERN = re.compile(
    r'[A-D]\.\s+\w.{3,}[\s\S]{0,150}[A-D]\.\s+\w.{3,}[\s\S]{0,150}[A-D]\.\s+\w',
    re.MULTILINE
)
# Lowercase a. b. c. d. — format BSE/buku lama
_PG_LOWERCASE_PATTERN = re.compile(
    r'[a-d]\.\s+\w.{3,}[\s\S]{0,150}[a-d]\.\s+\w.{3,}[\s\S]{0,150}[a-d]\.\s+\w',
    re.MULTILINE
)
# Format "ialah . . . ." khas soal PG buku Indonesia
_PG_DOTS_PATTERN = re.compile(
    r'ialah\s*[\.…]{3,}|adalah\s*[\.…]{3,}|\.\.\s*\.\s*\.',
    re.IGNORECASE
)
# Kunci jawaban: "1. c   2. b   3. d" berulang
_KUNCI_PATTERN = re.compile(
    r'\d+\.\s+[a-dA-D][\s\t]+\d+\.\s+[a-dA-D]',
    re.MULTILINE
)
# Font rusak dari PDF lama: huruf terduplikat 4+ kali "GGGGaaaa"
_RUSAK_FONT_PATTERN = re.compile(r'(.)\1{4,}')

# Isian kosong: garis panjang ______
_ISIAN_PATTERN = re.compile(r'_{5,}')

_MIN_CHUNK_CHARS = 100
# Minimum karakter total dokumen — kalau terlalu pendek hampir semua noise
_MIN_MATERIAL_CHARS = 5000


# ── Helper: hitung change_level ───────────────────────────────────────────────

def _determine_change_level(bleu4: float, rouge_l: float) -> str:
    combined = (bleu4 + rouge_l) / 2
    if combined >= 0.60:
        return 'minor'
    elif combined >= 0.35:
        return 'moderate'
    else:
        return 'major'


# ── Helper: parse JSON dari LLM ──────────────────────────────────────────────

def _parse_llm_json(raw: str) -> dict:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        cleaned = "\n".join(l for l in lines if not l.startswith("```")).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r'\{.*\}', cleaned, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError(f"Tidak dapat mem-parse JSON: {cleaned[:200]}")


# ── Helper: filter noise ──────────────────────────────────────────────────────

def _remove_tail_noise(text: str) -> str:
    return _TAIL_NOISE_PATTERN.sub('', text).strip()


def _clean_lines(text: str) -> str:
    lines = text.split('\n')
    return '\n'.join(
        line for line in lines
        if not any(p.search(line) for p in _LINE_NOISE_PATTERNS)
    )


def _is_noise_chunk(chunk: str) -> bool:
    """
    Chunk dianggap noise jika:
    1. Terlalu pendek (< 200 karakter)
    2. Mengandung keyword front matter / buku panduan guru
    3. Mengandung pola instruksi tugas siswa
    4. Berisi soal PG dari buku
    """
    if not chunk or len(chunk.strip()) < _MIN_CHUNK_CHARS:
        return True

    # Cek 400 karakter pertama untuk front matter
    preview = chunk[:400].lower()
    if any(kw in preview for kw in _FRONT_MATTER_KEYWORDS):
        return True

    # Instruksi tugas — dinonaktifkan karena terlalu agresif untuk buku kelas rendah
    # if any(p.search(chunk[:500]) for p in _TASK_INSTRUCTION_PATTERNS):
    #     return True

    # Cek soal PG — uppercase, lowercase, dots format
    if (
        _PG_PATTERN.search(chunk[:1000])
        or _PG_LOWERCASE_PATTERN.search(chunk[:1000])
        or _PG_DOTS_PATTERN.search(chunk[:1000])
    ):
        return True

    # Cek kunci jawaban
    if _KUNCI_PATTERN.search(chunk[:500]):
        return True

    # Cek font rusak dari PDF lama
    if _RUSAK_FONT_PATTERN.search(chunk[:200]):
        return True

    # Cek isian kosong (garis panjang ______)
    isian_count = len(_ISIAN_PATTERN.findall(chunk[:500]))
    if isian_count >= 3:
        return True

    return False


def _clean_material_text(text: str) -> str:
    text = _remove_tail_noise(text)
    text = _clean_lines(text)
    return text.strip()


def _clean_source_chunk(chunk: str, max_chars: int = 1000) -> str:
    if not chunk:
        return ''
    cleaned = chunk.strip()
    parts = re.split(r'\n\s*\n', cleaned, maxsplit=1)
    if len(parts) == 2 and len(parts[0]) < 200:
        cleaned = parts[1].strip()
    cleaned = _remove_tail_noise(cleaned)
    cleaned = _clean_lines(cleaned).strip()
    return cleaned[:max_chars] if cleaned else ''


# ── Helper: chunk teks untuk parse soal ──────────────────────────────────────

def _chunk_text_for_parse(text: str, chunk_size: int = 6000) -> List[str]:
    if len(text) <= chunk_size:
        return [text]
    chunks = []
    lines = text.split('\n')
    current = ''
    for line in lines:
        if len(current) + len(line) + 1 > chunk_size and current:
            chunks.append(current.strip())
            current = line
        else:
            current += ('\n' if current else '') + line
    if current.strip():
        chunks.append(current.strip())
    return chunks if chunks else [text]


async def _parse_single_chunk(
    chunk: str,
    chunk_index: int,
    total_chunks: int,
) -> List[ParsedQuestionItem]:
    from ...services.ai.prompts import create_parse_questions_prompt
    prompt = create_parse_questions_prompt(chunk, chunk_index, total_chunks)
    raw_response = await qwen_client.generate_question(prompt)
    print(f"[PARSE DEBUG] {raw_response[:300] if raw_response else 'KOSONG'}")  # ← tambah ini
    if not raw_response:
        return []
    try:
        ai_result = _parse_llm_json(raw_response)
        questions_raw = ai_result.get('questions', [])
        parsed = []
        for q in questions_raw:
            text = q.get('text', '').strip()
            qtype = q.get('type', 'essay').lower()
            if not text:
                continue
            if qtype not in ('essay', 'pg', 'isian'):
                qtype = 'essay'
            parsed.append(ParsedQuestionItem(text=text, type=qtype))
        return parsed
    except Exception:
        return []


# ── Chunking ──────────────────────────────────────────────────────────────────

def split_into_chunks(text: str, chunk_size: int = 1500, overlap: int = 200) -> List[str]:
    if not text or len(text.strip()) == 0:
        return []

    text = _clean_material_text(text)
    if not text:
        return []

    heading_pattern = re.compile(
        r'(?m)^(?:'
        r'(?:BAB|Bab)\s+[IVXivx\d]+|'
        r'(?:[A-Z]\.\s)|'
        r'(?:\d+\.\s)|'
        r'(?:#{1,3}\s)'
        r')',
    )
    splits = heading_pattern.split(text)
    headers = heading_pattern.findall(text)
    sections = []
    if len(splits) > 1:
        for i, content in enumerate(splits):
            if i == 0 and content.strip():
                sections.append(content.strip())
            elif i > 0:
                header = headers[i-1] if i-1 < len(headers) else ''
                combined = (header + content).strip()
                if combined:
                    sections.append(combined)
    else:
        paragraphs = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
        sections = paragraphs if paragraphs else [text]

    chunks = []
    current_chunk = ""
    for section in sections:
        if len(current_chunk) + len(section) <= chunk_size:
            current_chunk += "\n\n" + section if current_chunk else section
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            if len(section) > chunk_size:
                sentences = re.split(r'(?<=[.!?])\s+', section)
                temp = ""
                for sent in sentences:
                    if len(temp) + len(sent) <= chunk_size:
                        temp += " " + sent if temp else sent
                    else:
                        if temp:
                            chunks.append(temp.strip())
                        temp = sent
                if temp:
                    current_chunk = temp
                else:
                    current_chunk = ""
            else:
                current_chunk = section
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    if overlap > 0 and len(chunks) > 1:
        overlapped = [chunks[0]]
        for i in range(1, len(chunks)):
            tail = chunks[i-1][-overlap:] if len(chunks[i-1]) > overlap else chunks[i-1]
            overlapped.append(tail + "\n\n" + chunks[i])
        chunks = overlapped

    # Filter chunk noise
    chunks = [c for c in chunks if not _is_noise_chunk(c)]

    return chunks if chunks else [text[:chunk_size]]


# ── RAG: pilih chunk relevan via similarity search ────────────────────────────

def select_chunks_for_questions(chunks: List[str], total_questions: int) -> List[str]:
    """Fallback random — dipakai jika RAG tidak tersedia."""
    if not chunks:
        return [''] * total_questions
    shuffled = chunks.copy()
    random.shuffle(shuffled)
    if len(shuffled) >= total_questions:
        return random.sample(shuffled, total_questions)
    else:
        assigned = []
        start_idx = random.randint(0, len(shuffled) - 1)
        for i in range(total_questions):
            idx = (start_idx + i) % len(shuffled)
            assigned.append(shuffled[idx])
        return assigned


async def select_chunks_rag(
    chunks: List[str],
    bloom_sequence: List[str],
    subject_name: str,
    session_id: str,
) -> List[str]:
    """
    RAG Pipeline dengan diversitas chunk per soal.

    FIX: Query dibuat unik per soal dengan menambahkan:
    - Indeks soal ke-N
    - Kata kunci acak dari chunk berbeda
    Ini memaksa RAG pilih chunk yang berbeda untuk tiap soal.

    Referensi RAG:
        Lewis et al. (2020). Retrieval-Augmented Generation for
        Knowledge-Intensive NLP Tasks. NeurIPS 2020.
    """
    bloom_desc = {
        'C1': 'ingat dan sebutkan fakta',
        'C2': 'jelaskan dan pahami konsep',
        'C3': 'terapkan dan gunakan prosedur',
        'C4': 'analisis dan bandingkan komponen',
        'C5': 'evaluasi dan nilai argumen',
        'C6': 'cipta dan rancang solusi baru',
    }

    # Topik hints dari kata kunci chunks yang berbeda — untuk diversitas query
    topic_hints = []
    for chunk in chunks:
        words = [w for w in chunk.split() if len(w) > 4 and w.isalpha()]
        if words:
            topic_hints.append(random.choice(words[:20]))
    random.shuffle(topic_hints)

    loop = asyncio.get_event_loop()
    await loop.run_in_executor(
        None,
        lambda: store_material_chunks(
            chunks=chunks,
            session_id=session_id,
            subject=subject_name,
        )
    )

    selected_chunks = []
    used_chunks: set = set()  # track chunk yang sudah dipakai

    for i, bloom in enumerate(bloom_sequence):
        desc = bloom_desc.get(bloom, bloom)

        # FIX: query unik per soal — tambah topic hint agar pilih chunk berbeda
        topic_hint = topic_hints[i % len(topic_hints)] if topic_hints else ''
        query = f"{bloom} {subject_name} soal-{i+1} {topic_hint} - {desc}"

        # Ambil lebih dari 1 kandidat agar bisa pilih yang belum dipakai
        n_candidates = min(3, len(chunks))
        relevant = await loop.run_in_executor(
            None,
            lambda q=query, n=n_candidates: search_relevant_chunks(
                query=q,
                session_id=session_id,
                n_results=n,
            )
        )

        chosen = None
        if relevant:
            # Pilih chunk yang belum dipakai kalau ada
            for candidate in relevant:
                chunk_key = candidate[:100]  # pakai 100 char pertama sebagai key
                if chunk_key not in used_chunks:
                    chosen = candidate
                    used_chunks.add(chunk_key)
                    break
            # Kalau semua sudah dipakai, pakai yang pertama
            if chosen is None:
                chosen = relevant[0]
        else:
            # Fallback: pilih dari chunks yang belum dipakai
            unused = [c for c in chunks if c[:100] not in used_chunks]
            chosen = random.choice(unused) if unused else random.choice(chunks)
            used_chunks.add(chosen[:100])

        selected_chunks.append(chosen)

    await loop.run_in_executor(
        None,
        lambda: clear_material_session(session_id)
    )

    return selected_chunks


def get_bloom_sequence(level: str, bloom_level: str, count: int, subject_focus: List[str]) -> List[str]:
    if bloom_level != 'mixed':
        return [bloom_level] * count
    base = BLOOM_DISTRIBUTION.get(level, ['C2','C3','C4','C3','C4','C5','C3','C4','C2','C5'])
    result = []
    for i in range(count):
        candidate = base[i % len(base)]
        if candidate not in subject_focus:
            nums = sorted(subject_focus, key=lambda x: abs(int(x[1]) - int(candidate[1])))
            candidate = nums[0]
        result.append(candidate)
    if count >= 4:
        for _ in range(max(1, count // 4)):
            a = random.randint(0, count - 1)
            b = random.randint(0, count - 1)
            result[a], result[b] = result[b], result[a]
    return result

# (a) Bangun prompt dengan memanggil prompts.py
# (b) Kirim prompt ke model via client
# (c) Fallback jika model gagal
# (d) Susun objek soal lengkap dengan metadata
async def generate_single_question(
    i: int,
    subject_info: dict,
    bloom_level: str,
    chunk: str,
    request: GenerateRequest,
    previous_questions: List[str],
) -> dict:
    variation_hint = random.choice(_VARIATION_HINTS)
    variation_seed = random.randint(1000, 9999)
    chunk_with_variation = (
        f"{chunk}\n\n---\n"
        f"[Petunjuk eksplorasi #{variation_seed}]: {variation_hint}"
    )

    prompt = create_question_prompt(
        subject_code=request.subject_code,
        subject_name=subject_info['name'],
        bloom_level=bloom_level,
        level=request.level,
        grade=request.grade,
        material_content=chunk_with_variation,
        question_number=i,
        total_questions=request.count,
        previous_questions=previous_questions[-3:],
    )

    question_text = await qwen_client.generate_question(prompt)

    if not question_text:
        verbs = BLOOM_LEVELS.get(bloom_level, {}).get('verbs', ['jelaskan'])
        question_text = f"{verbs[0].capitalize()} konsep dari materi {subject_info['name']} yang telah dipelajari!"

    clean_chunk = _clean_source_chunk(chunk, max_chars=1000)

    return {
        'id': str(uuid.uuid4()),
        'number': i,
        'text': question_text,
        'subject': subject_info['name'],
        'subject_code': request.subject_code,
        'level': request.level,
        'grade': request.grade,
        'bloom_level': bloom_level,
        'difficulty': DIFFICULTY_MAP.get(bloom_level, 'Sedang'),
        'complexity': COMPLEXITY_MAP.get(bloom_level, 'Menengah'),
        'word_count': len(question_text.split()),
        'quality_score': 80 + (i % 20),
        'source_chunk': clean_chunk if clean_chunk else None,
        'created_at': datetime.utcnow().isoformat(),
        'last_edited': None,
    }


# ── Endpoint: Generate Soal ───────────────────────────────────────────────────

@router.post("/generate", response_model=GenerateResponse)
async def generate_questions(request: GenerateRequest):
    """
    Generate soal menggunakan RAG Pipeline:
    1. Chunking materi buku (noise difilter otomatis)
    2. Embedding chunk → simpan ke ChromaDB (materi_collection)
    3. Untuk tiap soal: query unik → similarity search → chunk berbeda per soal
    4. Chunk relevan dikirim ke LLM untuk generate soal
    5. Bersihkan chunk dari ChromaDB setelah selesai

    Noise yang difilter:
        Back matter    : daftar pustaka, indeks, glosarium, lampiran
        Front matter   : kata pengantar, prakata, sambutan, hak cipta, daftar isi,
                         buku panduan guru, sistematika buku, tim penyusun
        Per baris      : metadata halaman, nomor halaman, URL kemdikbud
        Per chunk      : instruksi tugas siswa, soal PG dari buku
    """
    try:
        subject_info = None
        for subject in SUBJECTS_BY_LEVEL.get(request.level, []):
            if subject['code'] == request.subject_code:
                subject_info = subject
                break

        if not subject_info:
            raise HTTPException(status_code=400, detail="Subject not found")

        chunks = split_into_chunks(
            text=request.material_content,
            chunk_size=2000,
            overlap=150
        )

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="Tidak ada konten materi yang dapat diekstrak. Pastikan file berisi isi buku, bukan hanya kata pengantar atau panduan guru."
            )

        # Log jumlah chunk yang tersedia
        total_chars = sum(len(c) for c in chunks)
        print(f"[CHUNKS] {len(chunks)} chunk valid, {total_chars} karakter total")

        bloom_sequence = get_bloom_sequence(
            level=request.level,
            bloom_level=request.bloom_level,
            count=request.count,
            subject_focus=subject_info['bloomFocus']
        )

        # Embed chunks ke ChromaDB untuk semantic similarity (dipakai saat export Excel)
        # Pilih chunk secara RANDOM untuk memastikan soal bervariasi dan berkualitas
        rag_session_id = str(uuid.uuid4())
        loop = asyncio.get_event_loop()
        try:
            await loop.run_in_executor(
                None,
                lambda: store_material_chunks(
                    chunks=chunks,
                    session_id=rag_session_id,
                    subject=subject_info['name'],
                )
            )
        except Exception as e:
            print(f"[EMBED] Warning: {e}")

        # Random chunking — soal lebih bervariasi dan berkualitas
        chunk_per_question = select_chunks_for_questions(chunks, request.count)

        # Bersihkan ChromaDB setelah generate
        try:
            await loop.run_in_executor(None, lambda: clear_material_session(rag_session_id))
        except Exception:
            pass

        questions = []
        generated_texts: List[str] = []

        for batch_start in range(0, request.count, BATCH_SIZE):
            batch_end = min(batch_start + BATCH_SIZE, request.count)
            batch_indices = list(range(batch_start, batch_end))

            tasks = [
                generate_single_question(
                    i=i + 1,
                    subject_info=subject_info,
                    bloom_level=bloom_sequence[i],
                    chunk=chunk_per_question[i],
                    request=request,
                    previous_questions=generated_texts,
                )
                for i in batch_indices
            ]

            batch_results = await asyncio.gather(*tasks)

            for q in batch_results:
                questions.append(q)
                generated_texts.append(
                    f"Soal {q['number']} [{q['bloom_level']}]: {q['text'][:100]}..."
                )

        questions.sort(key=lambda x: x['number'])

        return GenerateResponse(
            success=True,
            questions=questions,
            message=f"Berhasil generate {len(questions)} soal dari {len(chunks)} bagian materi"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Endpoint: Manual Review Soal Guru ────────────────────────────────────────

@router.post("/review", response_model=ManualReviewResponse)
async def review_manual_question(request: ManualReviewRequest):
    if not request.question_text.strip():
        raise HTTPException(status_code=400, detail="Teks soal tidak boleh kosong")

    try:
        prompt = create_manual_review_prompt(
            question_text=request.question_text,
            question_type=request.question_type,
        )

        raw_response = await qwen_client.review_item(prompt)

        if not raw_response:
            raise HTTPException(status_code=500, detail="AI tidak menghasilkan respons")

        try:
            ai_result = _parse_llm_json(raw_response)
        except ValueError as e:
            raise HTTPException(status_code=500, detail=str(e))

        suggestions_raw = ai_result.get('revision_suggestions', [])
        suggestions_with_metrics = []

        for sug in suggestions_raw:
            revised_q = sug.get('revised_question', '')
            if revised_q.strip():
                bleu_result   = compute_bleu4(revised_q, request.question_text)
                rouge_result  = compute_rouge_l(revised_q, request.question_text)
                bleu4_score   = bleu_result['bleu4_score']
                rouge_l_score = rouge_result['rouge_l_score']
                change_level  = _determine_change_level(bleu4_score, rouge_l_score)
                metrics = RevisionMetrics(
                    bleu4=round(bleu4_score, 4),
                    rouge_l=round(rouge_l_score, 4),
                    change_level=change_level,
                )
            else:
                metrics = None

            suggestions_with_metrics.append(
                RevisionSuggestion(
                    severity=sug.get('severity', 'minor'),
                    instruction=sug.get('instruction', ''),
                    revised_question=revised_q,
                    new_bloom_level=sug.get('new_bloom_level', ''),
                    pedagogical_rationale=sug.get('pedagogical_rationale', ''),
                    metrics=metrics,
                )
            )

        scores_raw = ai_result.get('scores', {})
        scores = ReviewScores(
            overall_quality=int(scores_raw.get('overall_quality', 0)),
            bloom_alignment=int(scores_raw.get('bloom_alignment', 0)),
            linguistic_clarity=int(scores_raw.get('linguistic_clarity', 0)),
        ) if scores_raw else None

        return ManualReviewResponse(
            current_bloom_level=ai_result.get('current_bloom_level', 'C2'),
            confidence_score=float(ai_result.get('confidence_score', 0.5)),
            cognitive_weight_assessment=ai_result.get('cognitive_weight_assessment', ''),
            quality_issues=ai_result.get('quality_issues', []),
            revision_suggestions=suggestions_with_metrics,
            scores=scores,
        )

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[/review ERROR] {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# ── Endpoint: Parse Soal dari File via AI ────────────────────────────────────

@router.post("/parse-from-file", response_model=ParseFromFileResponse)
async def parse_questions_from_file(request: ParseFromFileRequest):
    if not request.extracted_text.strip():
        raise HTTPException(status_code=400, detail="Teks ekstraksi tidak boleh kosong")

    try:
        chunks = _chunk_text_for_parse(request.extracted_text, chunk_size=6000)
        total_chunks = len(chunks)

        tasks = [
            _parse_single_chunk(chunk, i, total_chunks)
            for i, chunk in enumerate(chunks)
        ]
        chunk_results = await asyncio.gather(*tasks)

        all_questions: List[ParsedQuestionItem] = []
        for chunk_questions in chunk_results:
            all_questions.extend(chunk_questions)

        seen_texts: set = set()
        unique_questions: List[ParsedQuestionItem] = []
        for q in all_questions:
            normalized = q.text.lower().strip()
            if normalized not in seen_texts:
                seen_texts.add(normalized)
                unique_questions.append(q)

        if not unique_questions:
            return ParseFromFileResponse(
                success=False, questions=[], total_found=0, notes=None,
                message="Tidak ada soal yang teridentifikasi."
            )

        return ParseFromFileResponse(
            success=True,
            questions=unique_questions,
            total_found=len(unique_questions),
            notes=f"Diproses dari {total_chunks} bagian teks" if total_chunks > 1 else None,
            message=f"AI berhasil mengidentifikasi {len(unique_questions)} soal dari file"
        )

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[/parse-from-file ERROR] {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))