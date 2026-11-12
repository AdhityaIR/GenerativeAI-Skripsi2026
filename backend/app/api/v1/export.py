# backend/app/api/v1/export.py
"""
Endpoint export hasil evaluasi soal ke Excel.
Kolom: No | Soal | Source Chunk | BLEU-4 | ROUGE-L | Semantic Similarity | Relevansi

Format metrik: desimal 0.0-1.0 sesuai standar paper akademik AQG
    BLEU-4               : Papineni et al. (2002), ACL 2002, pp. 311-318
    ROUGE-L              : Lin, C.Y. (2004), ACL Workshop 2004, pp. 74-81
    Semantic Similarity  : Reimers & Gurevych (2019), Sentence-BERT, EMNLP 2019
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from ...services.analysis.metric import compute_bleu4, compute_rouge_l
from ...services.analysis.vector_store import get_model

router = APIRouter()


# ── Schema ────────────────────────────────────────────────────────────────────

class QuestionExportItem(BaseModel):
    number: int
    text: str
    bloom_level: Optional[str] = None
    difficulty: Optional[str] = None
    source_chunk: Optional[str] = None


class ExportRequest(BaseModel):
    questions: List[QuestionExportItem]
    session_title: Optional[str] = 'Soal'
    subject: Optional[str] = ''
    level: Optional[str] = ''
    grade: Optional[str] = ''


# ── Helper: hitung semantic similarity ───────────────────────────────────────

def _compute_semantic_similarity(text1: str, text2: str) -> float:
    """
    Hitung cosine similarity antara 2 teks menggunakan Sentence-BERT.
    Model: paraphrase-multilingual-MiniLM-L12-v2 (support Bahasa Indonesia)

    Referensi:
        Reimers, N. & Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings
        using Siamese BERT-Networks. EMNLP 2019.

    Threshold interpretasi:
        >= 0.45 → Tinggi  (makna sangat mirip)
        >= 0.28 → Sedang  (ada kemiripan makna)
        <  0.28 → Rendah  (makna berbeda)
    """
    try:
        import numpy as np
        model = get_model()
        emb1 = model.encode([text1], convert_to_tensor=False)[0]
        emb2 = model.encode([text2], convert_to_tensor=False)[0]

        # Cosine similarity
        dot   = float(np.dot(emb1, emb2))
        norm1 = float(np.linalg.norm(emb1))
        norm2 = float(np.linalg.norm(emb2))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        sim = dot / (norm1 * norm2)
        return round(max(0.0, min(1.0, sim)), 6)
    except Exception as e:
        print(f"[semantic_similarity] Error: {e}")
        return 0.0


def _semantic_level(score: float) -> str:
    if score >= 0.45:
        return 'Tinggi'
    elif score >= 0.28:
        return 'Sedang'
    return 'Rendah'


# ── Helpers styling ───────────────────────────────────────────────────────────

def _border():
    s = Side(style='thin', color='D0D0D0')
    return Border(left=s, right=s, top=s, bottom=s)

def _header_fill():
    return PatternFill('solid', start_color='2D3A8C')

def _alt_fill(idx):
    return PatternFill('solid', start_color='FFFFFF' if idx % 2 == 0 else 'F5F7FF')

def _level_fill(level):
    return PatternFill('solid', start_color={
        'Tinggi': 'C6EFCE', 'Sedang': 'FFEB9C', 'Rendah': 'FFC7CE'
    }.get(level, 'FFFFFF'))

def _level_font_color(level):
    return {'Tinggi': '276221', 'Sedang': '9C5700', 'Rendah': '9C0006'}.get(level, '000000')


# ── Endpoint ──────────────────────────────────────────────────────────────────

@router.post("/export/soal-evaluasi")
async def export_soal_evaluasi(request: ExportRequest):
    """
    Export soal + source chunk + metrik ke Excel.

    Kolom:
        No | Soal | Source Chunk | BLEU-4 | ROUGE-L | Semantic Similarity | Relevansi

    Relevansi ditentukan dari Semantic Similarity (metrik utama):
        Tinggi : >= 0.45
        Sedang : >= 0.28
        Rendah : <  0.28

    BLEU-4 & ROUGE-L sebagai metrik pendukung (format desimal 0.0-1.0).
    """
    if not request.questions:
        raise HTTPException(status_code=400, detail="Tidak ada soal untuk diekspor")

    wb = Workbook()
    ws = wb.active
    ws.title = "Evaluasi Soal"
    b = _border()

    # ── Title ─────────────────────────────────────────────────────────────────
    ws.merge_cells('A1:G1')
    t = ws['A1']
    t.value = f"Hasil Evaluasi Soal - {request.session_title}"
    t.font = Font(name='Arial', bold=True, size=13, color='1E1B4B')
    t.alignment = Alignment(horizontal='center', vertical='center')
    t.fill = PatternFill('solid', start_color='EEF2FF')
    ws.row_dimensions[1].height = 30

    # ── Info ──────────────────────────────────────────────────────────────────
    ws.merge_cells('A2:G2')
    info = ws['A2']
    info.value = (
        f"Mata Pelajaran: {request.subject or '-'}  |  "
        f"Jenjang: {request.level or '-'}  |  "
        f"Kelas: {request.grade or '-'}  |  "
        f"Total Soal: {len(request.questions)}"
    )
    info.font = Font(name='Arial', size=10, color='4B5563')
    info.alignment = Alignment(horizontal='center')
    info.fill = PatternFill('solid', start_color='F5F7FF')
    ws.row_dimensions[2].height = 18
    ws.row_dimensions[3].height = 6

    # ── Header ────────────────────────────────────────────────────────────────
    headers = [
        'No', 'Soal', 'Source Chunk (Materi Referensi)',
        'BLEU-4', 'ROUGE-L', 'Semantic\nSimilarity', 'Relevansi'
    ]
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col, value=h)
        cell.font = Font(name='Arial', bold=True, color='FFFFFF', size=11)
        cell.fill = _header_fill()
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = b
    ws.row_dimensions[4].height = 30

    # ── Column widths ─────────────────────────────────────────────────────────
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 48
    ws.column_dimensions['C'].width = 52
    ws.column_dimensions['D'].width = 13
    ws.column_dimensions['E'].width = 13
    ws.column_dimensions['F'].width = 14
    ws.column_dimensions['G'].width = 14

    # ── Data rows ─────────────────────────────────────────────────────────────
    bleu_scores  = []
    rouge_scores = []
    sem_scores   = []
    dist = {'Tinggi': 0, 'Sedang': 0, 'Rendah': 0}

    for idx, q in enumerate(request.questions):
        row = idx + 5
        alt = _alt_fill(idx)

        if q.source_chunk and q.source_chunk.strip():
            bleu_r  = compute_bleu4(q.text, q.source_chunk)
            rouge_r = compute_rouge_l(q.text, q.source_chunk)
            sem     = _compute_semantic_similarity(q.text, q.source_chunk)

            b4   = round(bleu_r['bleu4_score'], 6)
            rl   = round(rouge_r['rouge_l_score'], 6)

            # Relevansi berdasarkan Semantic Similarity (metrik utama)
            level = _semantic_level(sem)

            bleu_scores.append(b4)
            rouge_scores.append(rl)
            sem_scores.append(sem)
            dist[level] += 1

            chunk_display = q.source_chunk[:400] + '...' if len(q.source_chunk) > 400 else q.source_chunk
        else:
            b4, rl, sem, level = None, None, None, '-'
            chunk_display = '(tidak tersedia)'

        values = [
            q.number,
            q.text,
            chunk_display,
            b4  if b4  is not None else '-',
            rl  if rl  is not None else '-',
            sem if sem is not None else '-',
            level,
        ]

        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.font = Font(name='Arial', size=10)
            cell.fill = alt
            cell.border = b
            cell.alignment = Alignment(
                vertical='top', wrap_text=True,
                horizontal='center' if col in (1, 4, 5, 6, 7) else 'left'
            )
            # Format desimal 6 angka untuk metrik numerik
            if col in (4, 5, 6) and isinstance(val, float):
                cell.number_format = '0.000000'
            # Warna kolom Relevansi
            if col == 7 and level in ('Tinggi', 'Sedang', 'Rendah'):
                cell.fill = _level_fill(level)
                cell.font = Font(name='Arial', size=10, bold=True,
                                 color=_level_font_color(level))

        ws.row_dimensions[row].height = 80

    ws.freeze_panes = 'A5'

    # ── Sheet 2: Ringkasan ────────────────────────────────────────────────────
    ws2 = wb.create_sheet("Ringkasan")
    ws2.column_dimensions['A'].width = 42
    ws2.column_dimensions['B'].width = 30

    def _h2(row, title):
        ws2.merge_cells(f'A{row}:B{row}')
        c = ws2.cell(row=row, column=1, value=title)
        c.font = Font(name='Arial', bold=True, size=11, color='FFFFFF')
        c.fill = PatternFill('solid', start_color='2D3A8C')
        c.alignment = Alignment(horizontal='left', vertical='center')
        ws2.row_dimensions[row].height = 22

    def _r2(row, label, value, bg='FFFFFF', bold_val=False, num_fmt=None):
        c1 = ws2.cell(row=row, column=1, value=label)
        c2 = ws2.cell(row=row, column=2, value=value)
        b2 = _border()
        for c in (c1, c2):
            c.font = Font(name='Arial', size=10, bold=(bold_val if c == c2 else False))
            c.fill = PatternFill('solid', start_color=bg)
            c.border = b2
        c2.alignment = Alignment(horizontal='center')
        if num_fmt and isinstance(value, float):
            c2.number_format = num_fmt

    ws2.merge_cells('A1:B1')
    t2 = ws2['A1']
    t2.value = "Ringkasan Evaluasi — BLEU-4, ROUGE-L & Semantic Similarity"
    t2.font = Font(name='Arial', bold=True, size=13, color='1E1B4B')
    t2.alignment = Alignment(horizontal='center', vertical='center')
    t2.fill = PatternFill('solid', start_color='EEF2FF')
    ws2.row_dimensions[1].height = 30

    r = 3
    _h2(r, "Informasi Sesi"); r += 1
    _r2(r, "Judul", request.session_title or '-'); r += 1
    _r2(r, "Mata Pelajaran", request.subject or '-'); r += 1
    _r2(r, "Jenjang / Kelas", f"{request.level or '-'} / {request.grade or '-'}"); r += 1
    _r2(r, "Total Soal", len(request.questions)); r += 1

    r += 1
    _h2(r, "Rata-rata Metrik (Skala 0.0-1.0)"); r += 1
    avg_b4  = round(sum(bleu_scores)  / len(bleu_scores),  6) if bleu_scores  else 0.0
    avg_rl  = round(sum(rouge_scores) / len(rouge_scores), 6) if rouge_scores else 0.0
    avg_sem = round(sum(sem_scores)   / len(sem_scores),   6) if sem_scores   else 0.0
    _r2(r, "Rata-rata BLEU-4",              avg_b4,  bg='F0FDF4', bold_val=True, num_fmt='0.000000'); r += 1
    _r2(r, "Rata-rata ROUGE-L",             avg_rl,  bg='F0FDF4', bold_val=True, num_fmt='0.000000'); r += 1
    _r2(r, "Rata-rata Semantic Similarity", avg_sem, bg='EEF2FF', bold_val=True, num_fmt='0.000000'); r += 1

    r += 1
    _h2(r, "Distribusi Relevansi (berdasarkan Semantic Similarity)"); r += 1
    total_eval = sum(dist.values()) or 1
    _r2(r, "Relevansi Tinggi  (sem >= 0.45)",
        f"{dist['Tinggi']} soal ({round(dist['Tinggi']/total_eval*100)}%)", bg='C6EFCE'); r += 1
    _r2(r, "Relevansi Sedang  (0.28 <= sem < 0.45)",
        f"{dist['Sedang']} soal ({round(dist['Sedang']/total_eval*100)}%)", bg='FFEB9C'); r += 1
    _r2(r, "Relevansi Rendah  (sem < 0.28)",
        f"{dist['Rendah']} soal ({round(dist['Rendah']/total_eval*100)}%)", bg='FFC7CE'); r += 1

    r += 1
    _h2(r, "Keterangan Metrik"); r += 1
    _r2(r, "Semantic Similarity (UTAMA)", "Cosine similarity embedding S-BERT — ukur kesamaan MAKNA soal vs materi"); r += 1
    _r2(r, "BLEU-4 (Pendukung)", "N-gram overlap 4 kata — wajar rendah karena soal parafrase materi (0.02-0.20)"); r += 1
    _r2(r, "ROUGE-L (Pendukung)", "Longest Common Subsequence — wajar rendah karena soal parafrase (0.10-0.45)"); r += 1
    _r2(r, "Catatan",
        "Semantic Similarity lebih valid untuk AQG karena mengukur kemiripan makna, bukan kata per kata (Reimers & Gurevych, 2019)"); r += 1

    r += 1
    _h2(r, "Referensi Ilmiah"); r += 1
    for label, ref in [
        ("Semantic Similarity", "Reimers, N. & Gurevych, I. (2019). Sentence-BERT. EMNLP 2019."),
        ("BLEU-4",   "Papineni, K., et al. (2002). BLEU. ACL 2002, pp. 311-318."),
        ("ROUGE-L",  "Lin, C.Y. (2004). ROUGE. ACL Workshop 2004, pp. 74-81."),
        ("AQG",      "Kurdi, G., et al. (2020). A Systematic Review of AQG. Int. J. AI in Education."),
        ("RAG",      "Lewis, P., et al. (2020). Retrieval-Augmented Generation. NeurIPS 2020."),
    ]:
        c1 = ws2.cell(row=r, column=1, value=label)
        c2 = ws2.cell(row=r, column=2, value=ref)
        c1.font = Font(name='Arial', size=9, bold=True)
        c2.font = Font(name='Arial', size=9, italic=True, color='1D4ED8')
        c2.alignment = Alignment(wrap_text=True)
        ws2.row_dimensions[r].height = 32
        r += 1

    # ── Save ──────────────────────────────────────────────────────────────────
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    filename = f"evaluasi_{(request.session_title or 'soal').replace(' ', '_')}.xlsx"
    return StreamingResponse(
        buffer,
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={'Content-Disposition': f'attachment; filename="{filename}"'}
    )