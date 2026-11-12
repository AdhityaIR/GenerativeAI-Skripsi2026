# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import questions, analysis, upload, auth, history
from app.core.database import Base, engine
from app.core.config import settings
from app.api.v1 import chapters as chapters_router
from app.api.v1 import export
# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="EduAssist API",
    description="AI Generator & Analisis Soal HOTS",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://192.168.1.6:3000",
        "http://192.168.1.4:3000",
        settings.FRONTEND_URL,
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router,      prefix="/api/v1/auth",      tags=["Authentication"])
app.include_router(questions.router, prefix="/api/v1/questions",  tags=["Questions"])
app.include_router(analysis.router,  prefix="/api/v1/analysis",   tags=["Analysis"])
app.include_router(upload.router,    prefix="/api/v1/upload",     tags=["Upload"])
app.include_router(history.router,   prefix="/api/v1/history",    tags=["History"])
app.include_router(chapters_router.router, prefix="/api/v1/chapters", tags=["chapters"])
app.include_router(export.router, prefix="/api/v1", tags=["Export"])

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "EduAssist API is running",
        "version": "2.0.0",
        "docs": "/docs",
    }

@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)