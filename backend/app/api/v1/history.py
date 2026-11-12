# backend/app/api/v1/history.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession
from sqlalchemy import desc
from typing import List, Optional
from ...core.database import get_db
from ...models.question import Session, Question
from ...core.security import get_current_user
from ...models.user import User
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()


# ── Schemas ──────────────────────────────────────────────────────────────────
class QuestionOut(BaseModel):
    id: int
    number: int
    text: str
    bloom_level: str
    difficulty: str
    complexity: str
    word_count: int
    quality_score: int
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class SessionOut(BaseModel):
    id: int
    title: Optional[str]
    subject: str
    subject_code: str
    level: str
    grade: str
    bloom_level: str
    question_count: int
    material_preview: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class SessionDetail(SessionOut):
    questions: List[QuestionOut] = []


class SaveSessionRequest(BaseModel):
    subject: str
    subject_code: str
    level: str
    grade: str
    bloom_level: str
    material_content: Optional[str] = ''
    questions: List[dict]


# ── Endpoints ─────────────────────────────────────────────────────────────────
@router.post("/sessions", response_model=SessionOut)
async def save_session(
    request: SaveSessionRequest,
    db: DBSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Simpan sesi generate soal ke database"""

    # Auto title
    level_label = {'sd': 'SD', 'smp': 'SMP', 'sma': 'SMA', 'smk': 'SMK'}.get(request.level, request.level.upper())
    title = f"{request.subject} - {level_label} Kelas {request.grade} - {datetime.now().strftime('%d %b %Y %H:%M')}"

    # Buat session
    session = Session(
        user_id=current_user.id,
        title=title,
        subject=request.subject,
        subject_code=request.subject_code,
        level=request.level,
        grade=request.grade,
        bloom_level=request.bloom_level,
        question_count=len(request.questions),
        material_preview=request.material_content[:200] if request.material_content else None,
    )
    db.add(session)
    db.flush()  # Dapat session.id

    # Simpan soal-soal
    for q in request.questions:
        question = Question(
            session_id=session.id,
            number=q.get('number', 0),
            text=q.get('text', ''),
            subject=request.subject,
            subject_code=request.subject_code,
            level=request.level,
            grade=request.grade,
            bloom_level=q.get('bloom_level', q.get('bloomLevel', 'C3')),
            difficulty=q.get('difficulty', 'Sedang'),
            complexity=q.get('complexity', 'Menengah'),
            word_count=q.get('word_count', q.get('wordCount', 0)),
            quality_score=q.get('quality_score', q.get('qualityScore', 80)),
        )
        db.add(question)

    db.commit()
    db.refresh(session)
    return session


@router.get("/sessions", response_model=List[SessionOut])
async def get_sessions(
    db: DBSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    limit: int = 20,
    offset: int = 0
):
    """Ambil semua sesi milik user (terbaru dulu)"""
    sessions = (
        db.query(Session)
        .filter(Session.user_id == current_user.id)
        .order_by(desc(Session.created_at))
        .offset(offset)
        .limit(limit)
        .all()
    )
    return sessions


@router.get("/sessions/{session_id}", response_model=SessionDetail)
async def get_session_detail(
    session_id: int,
    db: DBSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Ambil detail sesi beserta semua soalnya"""
    session = db.query(Session).filter(
        Session.id == session_id,
        Session.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Sesi tidak ditemukan")

    return session


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: int,
    db: DBSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Hapus sesi dan semua soalnya"""
    session = db.query(Session).filter(
        Session.id == session_id,
        Session.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Sesi tidak ditemukan")

    db.delete(session)
    db.commit()
    return {"message": "Sesi berhasil dihapus"}


@router.get("/sessions/stats/summary")
async def get_history_stats(
    db: DBSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Statistik history soal user"""
    total_sessions = db.query(Session).filter(Session.user_id == current_user.id).count()
    total_questions = db.query(Question).join(Session).filter(Session.user_id == current_user.id).count()

    return {
        "total_sessions": total_sessions,
        "total_questions": total_questions,
    }