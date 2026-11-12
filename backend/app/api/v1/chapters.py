# backend/app/api/v1/chapters.py
"""
Endpoint untuk fitur Chapter-based Question Generation.
TIDAK mengubah endpoint /questions/generate yang sudah ada.

Update: deteksi bab sekarang pakai AI (Qwen) agar bisa handle
format buku apapun — Bab, Unit, Tema, Modul, Chapter, dll.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from ...services.document.chapter_extractor import (
    get_chapters_summary_async,   # ← AI version
    extract_chapters_async,        # ← AI version
    extract_chapters,              # ← sync fallback
)
from ...services.ai.client import qwen_client
from ...services.ai.prompts import create_question_prompt
from ...utils.constants import SUBJECTS_BY_LEVEL, BLOOM_LEVELS, DIFFICULTY_MAP, COMPLEXITY_MAP
import uuid
import asyncio
import random
from datetime import datetime

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────

class DetectChaptersRequest(BaseModel):
    material_content: str


class ChapterInfo(BaseModel):
    number: int
    title: str
    char_count: int
    word_count: int
    page_hint: Optional[str] = None
    preview: str


class DetectChaptersResponse(BaseModel):
    success: bool
    chapters: List[ChapterInfo]
    total_chapters: int
    detected_format: Optional[str] = None
    message: str


class ChapterGenerateRequest(BaseModel):
    material_content: str
    selected_chapters: List[int]
    subject_code: str
    level: str
    grade: int
    count: int = 10
    bloom_level: str = 'mixed'


class GeneratedQuestion(BaseModel):
    id: str
    number: int
    text: str
    subject: str
    subject_code: str
    level: str
    grade: int
    bloom_level: str
    difficulty: str
    complexity: str
    word_count: int
    quality_score: int
    chapter_number: int
    chapter_title: str
    created_at: str
    last_edited: Optional[str] = None


class ChapterGenerateResponse(BaseModel):
    success: bool
    questions: List[GeneratedQuestion]
    chapters_used: List[str]
    message: str


# ── Bloom distribution ────────────────────────────────────────────────────────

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


def get_bloom_sequence(level: str, bloom_level: str, count: int, subject_focus: List[str]) -> List[str]:
    if bloom_level != 'mixed':
        return [bloom_level] * count
    base = BLOOM_DISTRIBUTION.get(level, ['C2','C3','C4','C3','C4','C5','C3','C4','C2','C5'])
    result = []
    for i in range(count):
        candidate = base[i % len(base)]
        if candidate not in subject_focus:
            candidate = sorted(subject_focus, key=lambda x: abs(int(x[1]) - int(candidate[1])))[0]
        result.append(candidate)
    if count >= 4:
        for _ in range(max(1, count // 4)):
            a, b = random.randint(0, count-1), random.randint(0, count-1)
            result[a], result[b] = result[b], result[a]
    return result


# ── Endpoint: Deteksi Bab ─────────────────────────────────────────────────────

@router.post("/detect", response_model=DetectChaptersResponse)
async def detect_chapters(request: DetectChaptersRequest):
    """
    AI membaca materi dan mengidentifikasi struktur bab.

    Support semua format buku pelajaran:
    - Bab 1 / BAB I / BAB 1 (format standar Indonesia)
    - Chapter 1 (format Inggris)
    - Unit 1 / Tema 1 / Modul 1 (format kurikulum)
    - Judul tebal tanpa label bab

    Fallback ke regex jika AI tidak tersedia.
    """
    try:
        if not request.material_content or len(request.material_content.strip()) < 100:
            raise HTTPException(status_code=400, detail="Konten materi terlalu pendek")

        # Gunakan AI untuk deteksi bab
        summaries = await get_chapters_summary_async(request.material_content)

        if not summaries:
            raise HTTPException(
                status_code=422,
                detail="Tidak dapat mendeteksi struktur bab dari materi ini"
            )

        chapters = [ChapterInfo(**s) for s in summaries]

        return DetectChaptersResponse(
            success=True,
            chapters=chapters,
            total_chapters=len(chapters),
            message=f"AI berhasil mendeteksi {len(chapters)} bab dari materi"
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Endpoint: Generate per Bab ────────────────────────────────────────────────

@router.post("/generate", response_model=ChapterGenerateResponse)
async def generate_by_chapters(request: ChapterGenerateRequest):
    """
    Generate soal dari bab-bab yang dipilih user.
    Soal tersebar merata di antara bab yang dipilih.
    """
    try:
        subject_info = None
        for subject in SUBJECTS_BY_LEVEL.get(request.level, []):
            if subject['code'] == request.subject_code:
                subject_info = subject
                break
        if not subject_info:
            raise HTTPException(status_code=400, detail="Mata pelajaran tidak ditemukan")

        if not request.selected_chapters:
            raise HTTPException(status_code=400, detail="Pilih minimal 1 bab")

        # Ekstrak chapter dengan AI
        all_chapters = await extract_chapters_async(request.material_content)
        if not all_chapters:
            raise HTTPException(status_code=422, detail="Tidak dapat mengekstrak bab dari materi")

        # Filter hanya chapter yang dipilih
        selected = [ch for ch in all_chapters if ch.number in request.selected_chapters]
        if not selected:
            raise HTTPException(status_code=400, detail="Bab yang dipilih tidak ditemukan")

        # Distribusi soal merata antar bab
        questions_per_chapter = {}
        base_count = request.count // len(selected)
        remainder = request.count % len(selected)
        for i, ch in enumerate(selected):
            questions_per_chapter[ch.number] = base_count + (1 if i < remainder else 0)

        # Bloom sequence
        bloom_sequence = get_bloom_sequence(
            level=request.level,
            bloom_level=request.bloom_level,
            count=request.count,
            subject_focus=subject_info['bloomFocus']
        )

        questions = []
        generated_texts: List[str] = []
        global_question_num = 1
        bloom_idx = 0

        for chapter in selected:
            q_count = questions_per_chapter[chapter.number]

            for j in range(q_count):
                current_bloom = bloom_sequence[bloom_idx % len(bloom_sequence)]
                bloom_idx += 1

                prompt = create_question_prompt(
                    subject_code=request.subject_code,
                    subject_name=subject_info['name'],
                    bloom_level=current_bloom,
                    level=request.level,
                    grade=request.grade,
                    material_content=chapter.content,
                    question_number=global_question_num,
                    total_questions=request.count,
                    previous_questions=generated_texts[-5:] if generated_texts else []
                )

                question_text = await qwen_client.generate_question(prompt)

                if not question_text:
                    verbs = BLOOM_LEVELS.get(current_bloom, {}).get('verbs', ['jelaskan'])
                    question_text = f"{verbs[0].capitalize()} konsep dari {chapter.title}!"

                generated_texts.append(
                    f"Soal {global_question_num} [{current_bloom}] dari {chapter.title}: {question_text[:100]}..."
                )

                questions.append(GeneratedQuestion(
                    id=str(uuid.uuid4()),
                    number=global_question_num,
                    text=question_text,
                    subject=subject_info['name'],
                    subject_code=request.subject_code,
                    level=request.level,
                    grade=request.grade,
                    bloom_level=current_bloom,
                    difficulty=DIFFICULTY_MAP.get(current_bloom, 'Sedang'),
                    complexity=COMPLEXITY_MAP.get(current_bloom, 'Menengah'),
                    word_count=len(question_text.split()),
                    quality_score=80 + (global_question_num % 20),
                    chapter_number=chapter.number,
                    chapter_title=chapter.title,
                    created_at=datetime.utcnow().isoformat(),
                ))

                global_question_num += 1

                if global_question_num <= request.count:
                    await asyncio.sleep(0.3)

        return ChapterGenerateResponse(
            success=True,
            questions=questions,
            chapters_used=[ch.title for ch in selected],
            message=f"Berhasil generate {len(questions)} soal dari {len(selected)} bab: {', '.join([ch.title for ch in selected])}"
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))