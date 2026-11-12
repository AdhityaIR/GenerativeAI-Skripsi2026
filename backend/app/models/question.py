# backend/app/models/question.py
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base


class Session(Base):
    """Satu sesi = satu kali generate soal oleh user"""
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    title = Column(String, nullable=True)          # auto: "{subject} - {grade} - {tanggal}"
    subject = Column(String, nullable=False)
    subject_code = Column(String, nullable=False)
    level = Column(String, nullable=False)          # sd/smp/sma/smk
    grade = Column(String, nullable=False)
    bloom_level = Column(String, nullable=False)    # mixed / C1-C6
    question_count = Column(Integer, default=0)
    material_preview = Column(Text, nullable=True)  # 200 char pertama materi
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relasi
    questions = relationship("Question", back_populates="session", cascade="all, delete-orphan")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=True)
    number = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    subject = Column(String, nullable=False)
    subject_code = Column(String, nullable=False)
    level = Column(String, nullable=False)
    grade = Column(String, nullable=False)
    bloom_level = Column(String, nullable=False)
    difficulty = Column(String, nullable=False)
    complexity = Column(String, nullable=False)
    word_count = Column(Integer, default=0)
    quality_score = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_edited = Column(DateTime(timezone=True), nullable=True)

    # Relasi
    session = relationship("Session", back_populates="questions")