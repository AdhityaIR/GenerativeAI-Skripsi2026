# backend/app/models/analysis.py

from sqlalchemy import Column, Integer, String, JSON, DateTime
from sqlalchemy.sql import func
from ..core.database import Base

class AnalysisResult(Base):
    __tablename__ = "analysis_results"
    
    id = Column(Integer, primary_key=True, index=True)
    question_ids = Column(JSON, nullable=False)
    bloom_distribution = Column(JSON, nullable=False)
    difficulty_distribution = Column(JSON, nullable=False)
    complexity_distribution = Column(JSON, nullable=False)
    avg_bloom = Column(String, nullable=False)
    avg_difficulty = Column(String, nullable=False)
    quality_score = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())