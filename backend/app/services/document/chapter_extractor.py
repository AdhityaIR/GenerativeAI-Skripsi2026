# backend/app/services/document/chapter_extractor.py
"""
Ekstrak teks per bab dari PDF/DOC/TXT.

Strategi deteksi bab (2 lapis):
    1. AI (Qwen) baca teks → identifikasi struktur bab apapun formatnya
       Support: Bab, BAB, Chapter, Unit, Tema, Modul, Bagian, dll
    2. Fallback regex → jika AI tidak tersedia atau teks terlalu pendek
"""
import re
import json
import asyncio
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Chapter:
    number: int
    title: str
    content: str
    char_count: int
    word_count: int
    page_hint: Optional[str] = None


# ── Regex fallback (format standar saja) ─────────────────────────────────────

BAB_PATTERNS = [
    re.compile(r'(?m)^(Bab\s+\d{1,2}[\s:.\-–]+[A-Za-z][^\n]{3,100})$', re.MULTILINE),
    re.compile(r'(?m)^(BAB\s+[IVXivx\d]{1,6}[\s:.\-–]+[^\n]{3,100})$', re.MULTILINE),
    re.compile(r'(?m)^(BAB\s+[IVXivx\d]{1,6})\s*$', re.MULTILINE),
    re.compile(r'(?m)^(Bab\s+\d{1,2})\s*$', re.MULTILINE),
    re.compile(r'(?m)^((?:CHAPTER|Chapter)\s+\d{1,2}[\s:.\-–]?[^\n]{0,100})$', re.MULTILINE),
    re.compile(r'(?m)^((?:UNIT|Unit)\s+\d{1,2}[\s:.\-–]?[^\n]{0,100})$', re.MULTILINE),
    re.compile(r'(?m)^((?:TEMA|Tema)\s+\d{1,2}[\s:.\-–]?[^\n]{0,100})$', re.MULTILINE),
    re.compile(r'(?m)^((?:MODUL|Modul)\s+\d{1,2}[\s:.\-–]?[^\n]{0,100})$', re.MULTILINE),
    re.compile(r'(?m)^((?:BAGIAN|Bagian)\s+\d{1,2}[\s:.\-–]?[^\n]{0,100})$', re.MULTILINE),
]


def _detect_chapters_regex(text: str) -> List[Dict]:
    """Deteksi bab pakai regex — fallback jika AI tidak tersedia."""
    if not text:
        return []

    best_matches = []
    for pattern in BAB_PATTERNS:
        matches = list(pattern.finditer(text))
        if len(matches) > len(best_matches):
            best_matches = matches

    if len(best_matches) < 2:
        return _fallback_split(text)

    chapters = []
    for i, match in enumerate(best_matches):
        start = match.start()
        end = best_matches[i + 1].start() if i + 1 < len(best_matches) else len(text)
        chapters.append({
            'title': match.group(0).strip(),
            'start': start,
            'end': end,
        })
    return chapters


def _fallback_split(text: str, max_chunks: int = 10) -> List[Dict]:
    """Split teks jadi bagian-bagian jika tidak ada struktur bab."""
    if not text:
        return []

    paragraphs = [p.strip() for p in re.split(r'\n\s*\n\s*\n', text) if p.strip()]

    if len(paragraphs) <= 1:
        chunk_size = max(len(text) // max_chunks, 500)
        chunks = []
        for i in range(0, len(text), chunk_size):
            chunks.append({
                'title': f'Bagian {len(chunks) + 1}',
                'start': i,
                'end': min(i + chunk_size, len(text)),
            })
        return chunks[:max_chunks]

    group_size = max(1, len(paragraphs) // max_chunks)
    result = []
    pos = 0
    for i in range(0, len(paragraphs), group_size):
        group = paragraphs[i:i + group_size]
        content = '\n\n'.join(group)
        first_line = group[0].split('\n')[0][:60] if group else ''
        result.append({
            'title': f'Bagian {len(result) + 1}: {first_line}' if len(first_line) > 5 else f'Bagian {len(result) + 1}',
            'start': pos,
            'end': pos + len(content),
        })
        pos += len(content) + 2
    return result[:max_chunks]


# ── AI-based chapter detection ────────────────────────────────────────────────

async def detect_chapters_with_ai(text: str) -> List[Dict]:
    """
    AI (Qwen) membaca teks dan mengidentifikasi struktur bab.

    Keunggulan vs regex:
    - Bisa deteksi format apapun: Bab, Unit, Tema, Modul, Chapter, dll
    - Bisa deteksi bab meski tidak ada label eksplisit (hanya judul tebal)
    - Bisa bedakan antara judul bab dan sub-judul
    - Mengembalikan posisi karakter tiap bab untuk ekstrak konten

    AI mengembalikan daftar bab dalam JSON, lalu konten tiap bab
    diekstrak dari teks asli berdasarkan posisi judul.
    """
    from ...services.ai.client import qwen_client

    # Ambil sampel teks — cukup 6000 karakter pertama untuk deteksi struktur
    # (struktur bab biasanya ada di awal buku)
    sample = text[:6000] if len(text) > 6000 else text

    prompt = f"""Kamu adalah sistem analisis struktur dokumen pendidikan.

Tugasmu: Baca teks berikut dan identifikasi SEMUA bab/bagian utama yang ada.

TEKS DOKUMEN:
{'='*50}
{sample}
{'='*50}

INSTRUKSI:
1. Identifikasi semua bab/bagian utama — apapun formatnya:
   - "Bab 1 / BAB I / BAB 1" → bab standar Indonesia
   - "Chapter 1" → format Inggris
   - "Unit 1 / Tema 1 / Modul 1" → format kurikulum
   - "PENDAHULUAN / PENUTUP" → bab tanpa nomor
   - Judul yang ditulis dengan HURUF KAPITAL SEMUA di baris sendiri → kemungkinan judul bab
2. Untuk setiap bab, berikan:
   - Nomor urut (1, 2, 3, ...)
   - Judul lengkap persis seperti di teks
   - Kutipan singkat kalimat PERTAMA dari isi bab (bukan judulnya)
3. Jika tidak ada struktur bab yang jelas → kembalikan array kosong
4. Abaikan: daftar isi, header/footer, nomor halaman, kata pengantar singkat

Jawab HANYA dalam format JSON (tanpa teks lain):
{{
  "chapters": [
    {{
      "number": 1,
      "title": "judul bab persis seperti di teks",
      "first_sentence": "kalimat pertama dari isi bab ini"
    }}
  ],
  "detected_format": "Bab/Chapter/Unit/Tema/Modul/Lainnya",
  "total": 0
}}"""

    try:
        raw = await qwen_client.generate_question(prompt)
        if not raw:
            return []

        # Parse JSON dari response AI
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            cleaned = "\n".join(l for l in lines if not l.startswith("```")).strip()

        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError:
            import re as re_module
            match = re_module.search(r'\{.*\}', cleaned, re_module.DOTALL)
            if match:
                result = json.loads(match.group())
            else:
                return []

        chapters_ai = result.get('chapters', [])
        if not chapters_ai:
            return []

        # Temukan posisi tiap bab di teks asli berdasarkan judulnya
        chapter_positions = []
        for ch in chapters_ai:
            title = ch.get('title', '').strip()
            if not title:
                continue

            # Cari judul di teks (case-insensitive, toleran spasi)
            pattern = re.compile(re.escape(title), re.IGNORECASE)
            match = pattern.search(text)

            if match:
                chapter_positions.append({
                    'number': ch.get('number', len(chapter_positions) + 1),
                    'title': title,
                    'start': match.start(),
                    'first_sentence': ch.get('first_sentence', ''),
                })
            else:
                # Jika judul persis tidak ditemukan, coba cari kata kunci utama
                words = title.split()
                if len(words) >= 2:
                    keyword = ' '.join(words[:3])
                    pattern2 = re.compile(re.escape(keyword), re.IGNORECASE)
                    match2 = pattern2.search(text)
                    if match2:
                        chapter_positions.append({
                            'number': ch.get('number', len(chapter_positions) + 1),
                            'title': title,
                            'start': match2.start(),
                            'first_sentence': ch.get('first_sentence', ''),
                        })

        if not chapter_positions:
            return []

        # Sort berdasarkan posisi di teks
        chapter_positions.sort(key=lambda x: x['start'])

        # Hitung end position tiap bab
        result_chapters = []
        for i, ch in enumerate(chapter_positions):
            end = chapter_positions[i + 1]['start'] if i + 1 < len(chapter_positions) else len(text)
            result_chapters.append({
                'title': ch['title'],
                'start': ch['start'],
                'end': end,
            })

        return result_chapters

    except Exception as e:
        print(f"AI chapter detection error: {e}")
        return []


# ── Main functions ────────────────────────────────────────────────────────────

def extract_chapters_sync(text: str) -> List[Chapter]:
    """
    Versi synchronous — pakai regex saja.
    Dipakai saat tidak bisa await (misal di context non-async).
    """
    if not text or len(text.strip()) < 100:
        return []

    chapter_defs = _detect_chapters_regex(text)

    if not chapter_defs:
        return [Chapter(
            number=1,
            title='Materi Keseluruhan',
            content=text.strip(),
            char_count=len(text),
            word_count=len(text.split()),
        )]

    chapters = []
    for ch in chapter_defs:
        content = text[ch['start']:ch['end']].strip()
        if not content or len(content) < 50:
            continue

        start_page = ch['start'] // 2500 + 1
        end_page = ch['end'] // 2500 + 1
        page_hint = f"hal. {start_page}–{end_page}" if start_page != end_page else f"hal. {start_page}"

        chapters.append(Chapter(
            number=len(chapters) + 1,
            title=ch['title'],
            content=content,
            char_count=len(content),
            word_count=len(content.split()),
            page_hint=page_hint,
        ))

    return chapters


async def extract_chapters_async(text: str) -> List[Chapter]:
    """
    Versi async — pakai AI dulu, fallback ke regex jika AI gagal.
    Ini yang dipakai oleh endpoint /chapters/detect.
    """
    if not text or len(text.strip()) < 100:
        return []

    # Coba AI dulu
    chapter_defs = await detect_chapters_with_ai(text)

    # Fallback ke regex jika AI tidak menghasilkan hasil
    if not chapter_defs:
        print("AI chapter detection gagal, fallback ke regex...")
        chapter_defs = _detect_chapters_regex(text)

    if not chapter_defs:
        return [Chapter(
            number=1,
            title='Materi Keseluruhan',
            content=text.strip(),
            char_count=len(text),
            word_count=len(text.split()),
        )]

    chapters = []
    for ch in chapter_defs:
        content = text[ch['start']:ch['end']].strip()
        if not content or len(content) < 50:
            continue

        start_page = ch['start'] // 2500 + 1
        end_page = ch['end'] // 2500 + 1
        page_hint = f"hal. {start_page}–{end_page}" if start_page != end_page else f"hal. {start_page}"

        chapters.append(Chapter(
            number=len(chapters) + 1,
            title=ch['title'],
            content=content,
            char_count=len(content),
            word_count=len(content.split()),
            page_hint=page_hint,
        ))

    return chapters


# Alias untuk backward compatibility dengan kode yang sudah ada
def extract_chapters(text: str) -> List[Chapter]:
    """Sync version untuk backward compatibility."""
    return extract_chapters_sync(text)


def get_chapters_summary(text: str) -> List[Dict]:
    """Sync version — pakai regex. Untuk AI version pakai get_chapters_summary_async."""
    chapters = extract_chapters_sync(text)
    return [
        {
            'number': ch.number,
            'title': ch.title,
            'char_count': ch.char_count,
            'word_count': ch.word_count,
            'page_hint': ch.page_hint,
            'preview': ch.content[:200] + '...' if len(ch.content) > 200 else ch.content,
        }
        for ch in chapters
    ]


async def get_chapters_summary_async(text: str) -> List[Dict]:
    """Async version — pakai AI untuk deteksi bab."""
    chapters = await extract_chapters_async(text)
    return [
        {
            'number': ch.number,
            'title': ch.title,
            'char_count': ch.char_count,
            'word_count': ch.word_count,
            'page_hint': ch.page_hint,
            'preview': ch.content[:200] + '...' if len(ch.content) > 200 else ch.content,
        }
        for ch in chapters
    ]