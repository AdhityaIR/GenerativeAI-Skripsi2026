# backend/app/schemas/analysis.py

from pydantic import BaseModel
from typing import Dict

class AnalysisStats(BaseModel):
    avg_bloom: str
    avg_difficulty: str
    quality_score: int
    bloom_distribution: Dict[str, int]
    difficulty_distribution: Dict[str, int]
    complexity_distribution: Dict[str, int]

class AnalysisResponse(BaseModel):
    success: bool
    stats: AnalysisStats
    message: str