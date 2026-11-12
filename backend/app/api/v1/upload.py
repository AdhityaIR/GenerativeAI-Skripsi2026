# backend/app/api/v1/upload.py
from fastapi import APIRouter, UploadFile, File, HTTPException
from ...services.file.parser import extract_text

router = APIRouter()

MAX_TEXT_CHARS = 1_000_000

VALID_TYPES = [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'text/plain',
]

VALID_EXTENSIONS = ('.pdf', '.doc', '.docx', '.xls', '.xlsx', '.txt')


@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    """Upload and extract text from file (PDF, Word, Excel, TXT)"""

    filename = file.filename or ""
    if (
        file.content_type not in VALID_TYPES
        and not filename.lower().endswith(VALID_EXTENSIONS)
    ):
        raise HTTPException(
            status_code=400,
            detail="Format file tidak didukung. Harap upload PDF, Word (.docx), Excel (.xlsx), atau TXT."
        )

    file_content = await file.read()
    if len(file_content) > 50 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Ukuran file terlalu besar. Maksimal 50MB."
        )

    ext = filename.lower().rsplit('.', 1)[-1] if '.' in filename else ''
    content_type = file.content_type or ''
    if ext in ('xls', 'xlsx'):
        content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    elif ext in ('doc', 'docx'):
        content_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    elif ext == 'pdf':
        content_type = 'application/pdf'

    extracted_text = await extract_text(file_content, content_type)

    if not extracted_text or len(extracted_text.strip()) < 10:
        raise HTTPException(
            status_code=500,
            detail="Gagal mengekstrak teks dari file. Pastikan file tidak kosong, bukan hasil scan/foto, dan tidak terproteksi."
        )

    cleaned_text = '\n'.join(
        line for line in extracted_text.splitlines()
        if line.strip()
    )

    is_truncated = len(cleaned_text) > MAX_TEXT_CHARS
    final_text = cleaned_text[:MAX_TEXT_CHARS] if is_truncated else cleaned_text

    # ── DEBUG ─────────────────────────────────────────────────────────────────
    total_chars = len(final_text)
    mid = total_chars // 2
    print("\n" + "="*60)
    print(f"[DEBUG] File   : {filename}")
    print(f"[DEBUG] Total  : {total_chars} karakter")
    print(f"[DEBUG] ── 500 KARAKTER PERTAMA ──")
    print(final_text[:500])
    print(f"[DEBUG] ── 500 KARAKTER TENGAH (pos {mid}) ──")
    print(final_text[mid:mid+500])
    print(f"[DEBUG] ── 500 KARAKTER AKHIR ──")
    print(final_text[-500:])
    print("="*60 + "\n")
    # ── END DEBUG ─────────────────────────────────────────────────────────────

    word_count      = len(final_text.split())
    char_count      = len(final_text)
    estimated_pages = round(char_count / 2500)

    return {
        "success": True,
        "filename": filename,
        "size": len(file_content),
        "content_type": file.content_type,
        "extracted_text": final_text,
        "stats": {
            "char_count": char_count,
            "word_count": word_count,
            "estimated_pages": estimated_pages,
            "is_truncated": is_truncated,
        }
    }