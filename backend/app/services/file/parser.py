# backend/app/services/file/parser.py
import io
import re
from typing import Optional

# pdfplumber lebih akurat untuk buku pelajaran (tabel, layout 2 kolom, dll)
try:
    import pdfplumber
    USE_PDFPLUMBER = True
except ImportError:
    from pypdf import PdfReader
    USE_PDFPLUMBER = False

from docx import Document

# Excel support
try:
    import openpyxl
    USE_OPENPYXL = True
except ImportError:
    USE_OPENPYXL = False


def clean_extracted_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    lines = [line.rstrip() for line in text.splitlines()]
    cleaned_lines = []
    empty_count = 0
    for line in lines:
        if line.strip() == '':
            empty_count += 1
            if empty_count <= 2:
                cleaned_lines.append('')
        else:
            empty_count = 0
            cleaned_lines.append(line)
    return '\n'.join(cleaned_lines).strip()


def is_new_question_line(line: str) -> bool:
    """Deteksi awal soal baru — TIDAK termasuk opsi PG a. b. c. d."""
    stripped = line.strip()
    if not stripped:
        return False
    if re.match(r'^\d+[\.\)]\s+\S', stripped):
        return True
    if re.match(r'^(?:Soal|No\.?)\s+\d+', stripped, re.IGNORECASE):
        return True
    return False


def is_pg_option(line: str) -> bool:
    """Deteksi opsi PG: A. B. C. D. a. b. c. d."""
    return bool(re.match(r'^[a-dA-D][\.\)]\s+\S', line.strip()))


def _ensure_question_separation(text: str) -> str:
    """
    Pastikan setiap soal bernomor diawali baris kosong
    agar parseQuestionsFromText di frontend bisa memisahnya.
    """
    lines = text.splitlines()
    result = []
    for line in lines:
        if is_new_question_line(line) and result and result[-1].strip() != '':
            result.append('')
        result.append(line)
    return '\n'.join(result)


# ── PDF ───────────────────────────────────────────────────────────────────

async def extract_text_from_pdf(file_content: bytes) -> str:
    if USE_PDFPLUMBER:
        return await _extract_pdf_pdfplumber(file_content)
    else:
        return await _extract_pdf_pypdf(file_content)


async def _extract_pdf_pdfplumber(file_content: bytes) -> str:
    try:
        text_parts = []
        with pdfplumber.open(io.BytesIO(file_content)) as pdf:
            total_pages = len(pdf.pages)
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text(
                    x_tolerance=3, y_tolerance=3,
                    layout=True, x_density=7.25, y_density=13,
                ) or ""
                if page_text.strip():
                    text_parts.append(f"\n[Halaman {i+1}/{total_pages}]\n{page_text}")
        full_text = '\n'.join(text_parts)
        full_text = _ensure_question_separation(full_text)
        return clean_extracted_text(full_text)
    except Exception as e:
        print(f"pdfplumber extraction error: {e}")
        return await _extract_pdf_pypdf(file_content)


async def _extract_pdf_pypdf(file_content: bytes) -> str:
    try:
        pdf_reader = PdfReader(io.BytesIO(file_content))
        text_parts = []
        total_pages = len(pdf_reader.pages)
        for i, page in enumerate(pdf_reader.pages):
            page_text = page.extract_text() or ""
            if page_text.strip():
                text_parts.append(f"\n[Halaman {i+1}/{total_pages}]\n{page_text}")
        full_text = '\n'.join(text_parts)
        full_text = _ensure_question_separation(full_text)
        return clean_extracted_text(full_text)
    except Exception as e:
        print(f"pypdf extraction error: {e}")
        return ""


# ── DOCX ──────────────────────────────────────────────────────────────────

async def extract_text_from_docx(file_content: bytes) -> str:
    try:
        doc = Document(io.BytesIO(file_content))
        text_parts = []
        current_question_lines = []

        for element in doc.element.body:
            tag = element.tag.split('}')[-1] if '}' in element.tag else element.tag

            if tag == 'p':
                para_text = ''.join(
                    run.text for run in element.findall(
                        './/{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'
                    )
                ).strip()

                if not para_text:
                    if current_question_lines:
                        text_parts.append('\n'.join(current_question_lines))
                        current_question_lines = []
                    continue

                if is_new_question_line(para_text):
                    if current_question_lines:
                        text_parts.append('\n'.join(current_question_lines))
                        current_question_lines = []
                    current_question_lines = [para_text]
                elif is_pg_option(para_text):
                    current_question_lines.append(para_text)
                else:
                    if current_question_lines:
                        current_question_lines.append(para_text)
                    else:
                        text_parts.append(para_text)

            elif tag == 'tbl':
                if current_question_lines:
                    text_parts.append('\n'.join(current_question_lines))
                    current_question_lines = []

                rows = element.findall(
                    './/{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tr'
                )
                for row in rows:
                    cells = row.findall(
                        './/{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tc'
                    )
                    cell_texts = []
                    for cell in cells:
                        cell_text = ''.join(
                            t.text for t in cell.findall(
                                './/{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'
                            ) if t.text
                        )
                        if cell_text.strip():
                            cell_texts.append(cell_text.strip())
                    if cell_texts:
                        text_parts.append(' | '.join(cell_texts))

        if current_question_lines:
            text_parts.append('\n'.join(current_question_lines))

        # Kunci: pisahkan dengan \n\n agar frontend bisa split per soal
        full_text = '\n\n'.join(p for p in text_parts if p.strip())
        return clean_extracted_text(full_text)

    except Exception as e:
        print(f"DOCX extraction error: {e}")
        return ""


# ── EXCEL ─────────────────────────────────────────────────────────────────

async def extract_text_from_excel(file_content: bytes) -> str:
    """
    Ekstrak soal dari Excel (.xlsx/.xls).
    Asumsi format kolom: No | Soal | (Opsi A) | (Opsi B) | (Opsi C) | (Opsi D)
    Setiap baris = 1 soal, dipisah dengan \n\n agar frontend bisa memisahnya.
    """
    if not USE_OPENPYXL:
        return ""

    try:
        wb = openpyxl.load_workbook(io.BytesIO(file_content), data_only=True)
        text_parts = []

        for sheet in wb.worksheets:
            rows = list(sheet.iter_rows(values_only=True))
            if not rows:
                continue

            # Deteksi baris header (skip kalau ada)
            start_row = 0
            first_row_vals = [str(c).lower() if c else '' for c in rows[0]]
            header_keywords = ['no', 'soal', 'pertanyaan', 'question', 'nomor']
            if any(kw in ' '.join(first_row_vals) for kw in header_keywords):
                start_row = 1  # skip header

            question_num = 1
            for row in rows[start_row:]:
                # Bersihkan nilai kosong
                cells = [str(c).strip() if c is not None else '' for c in row]
                non_empty = [c for c in cells if c]

                if not non_empty:
                    continue

                # Deteksi format kolom
                # Format 1: [No, Soal, A, B, C, D] → 6+ kolom
                # Format 2: [No, Soal] → 2 kolom
                # Format 3: [Soal saja] → 1 kolom

                if len(cells) >= 6:
                    # Kemungkinan PG: No | Soal | A | B | C | D
                    no_col    = cells[0] if cells[0] else str(question_num)
                    soal_col  = cells[1] if len(cells) > 1 else ''
                    opsi_a    = cells[2] if len(cells) > 2 and cells[2] else ''
                    opsi_b    = cells[3] if len(cells) > 3 and cells[3] else ''
                    opsi_c    = cells[4] if len(cells) > 4 and cells[4] else ''
                    opsi_d    = cells[5] if len(cells) > 5 and cells[5] else ''

                    if soal_col:
                        # Format soal bernomor
                        # Cek apakah no_col sudah angka
                        no_str = no_col if re.match(r'^\d+', no_col) else str(question_num)
                        lines = [f"{no_str}. {soal_col}"]
                        if opsi_a: lines.append(f"A. {opsi_a}")
                        if opsi_b: lines.append(f"B. {opsi_b}")
                        if opsi_c: lines.append(f"C. {opsi_c}")
                        if opsi_d: lines.append(f"D. {opsi_d}")
                        text_parts.append('\n'.join(lines))
                        question_num += 1

                elif len(cells) >= 2:
                    # Format: [No, Soal] atau [Soal, ...]
                    no_col   = cells[0] if cells[0] else str(question_num)
                    soal_col = cells[1] if cells[1] else ''
                    if soal_col:
                        no_str = no_col if re.match(r'^\d+', no_col) else str(question_num)
                        text_parts.append(f"{no_str}. {soal_col}")
                        question_num += 1

                else:
                    # 1 kolom: langsung teks soal
                    soal_text = cells[0]
                    if soal_text and len(soal_text) > 5:
                        if not re.match(r'^\d+[\.\)]', soal_text):
                            soal_text = f"{question_num}. {soal_text}"
                        text_parts.append(soal_text)
                        question_num += 1

        # Pisah dengan \n\n agar frontend bisa split
        full_text = '\n\n'.join(p for p in text_parts if p.strip())
        return clean_extracted_text(full_text)

    except Exception as e:
        print(f"Excel extraction error: {e}")
        return ""


# ── TXT ───────────────────────────────────────────────────────────────────

async def extract_text_from_txt(file_content: bytes) -> str:
    for encoding in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']:
        try:
            text = file_content.decode(encoding)
            text = _ensure_question_separation(text)
            return clean_extracted_text(text)
        except (UnicodeDecodeError, Exception):
            continue
    return ""


# ── Main dispatcher ───────────────────────────────────────────────────────

async def extract_text(file_content: bytes, file_type: str) -> str:
    """Ekstrak teks berdasarkan tipe file"""
    if 'pdf' in file_type or file_type == 'application/pdf':
        return await extract_text_from_pdf(file_content)
    elif 'word' in file_type or 'document' in file_type or 'msword' in file_type:
        return await extract_text_from_docx(file_content)
    elif 'excel' in file_type or 'spreadsheet' in file_type or 'xls' in file_type:
        return await extract_text_from_excel(file_content)
    else:
        return await extract_text_from_txt(file_content)