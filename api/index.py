import sys
import os
import io
import json
from pathlib import Path
from typing import Optional, List

# Ensure repository root is on sys.path for importing core modules
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Load environment variables
from dotenv import load_dotenv
load_dotenv(ROOT_DIR / ".env")

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from core.parser import extract_text
from core.matcher import ResumeMatcherAgent
from core.recommendations import (
    get_job_search_portals,
    get_roadmap_recommendations,
    detect_role_from_text,
)

app = FastAPI(
    title="Next Move AI API",
    description="Intelligent Resume Matcher & Career Launcher powered by Gemini",
    version="2.0.0",
)

# Enable CORS for local testing and Vercel deployments
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PUBLIC_DIR = ROOT_DIR / "public"
if PUBLIC_DIR.exists():
    assets_dir = PUBLIC_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/")
    async def serve_index():
        index_file = PUBLIC_DIR / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))
        return {"status": "ok", "app": "Next Move AI"}

@app.get("/api/health")
def health_check():
    api_key = os.environ.get("GEMINI_API_KEY", "")
    return {
        "status": "healthy",
        "app": "Next Move AI",
        "version": "2.0.0",
        "gemini_configured": bool(api_key and not api_key.startswith("your_")),
    }

@app.post("/api/analyze")
async def analyze_match(
    resume_file: Optional[UploadFile] = File(None),
    resume_text: Optional[str] = Form(None),
    jd_file: Optional[UploadFile] = File(None),
    jd_text: Optional[str] = Form(None),
):
    try:
        final_resume_text = ""
        final_jd_text = ""

        # 1. Extract resume text from uploaded file if provided
        if resume_file and resume_file.filename:
            file_bytes = await resume_file.read()
            if len(file_bytes) > 0:
                final_resume_text = extract_text(io.BytesIO(file_bytes), resume_file.filename)

        # 2. Fall back to direct resume text input
        if not final_resume_text.strip() and resume_text:
            final_resume_text = resume_text.strip()

        # 3. Extract JD text from uploaded file if provided
        if jd_file and jd_file.filename:
            jd_bytes = await jd_file.read()
            if len(jd_bytes) > 0:
                final_jd_text = extract_text(io.BytesIO(jd_bytes), jd_file.filename)

        # 4. Fall back to direct JD text input
        if not final_jd_text.strip() and jd_text:
            final_jd_text = jd_text.strip()

        if not final_resume_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Please upload a resume (PDF/DOCX/TXT) or paste your resume text.",
            )

        if not final_jd_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Please upload a job description file (PDF/DOCX/TXT) or paste the job description text.",
            )

        # 5. Run AI Resume Matcher Agent
        agent = ResumeMatcherAgent()
        report = agent.analyze(final_resume_text, final_jd_text)

        # 6. Prefer AI-extracted target role; fall back to heuristic detector only if empty
        ai_role = (report.target_role or "").strip()
        if ai_role and ai_role.lower() not in {"unknown", "n/a", "none", "target role"}:
            target_role = ai_role
        else:
            target_role = detect_role_from_text(final_jd_text)
            report.target_role = target_role

        # 7. Extract top matched skills and missing skills
        top_skills = report.present_keywords[:3] if report.present_keywords else []
        missing_skills = report.missing_keywords if report.missing_keywords else []

        # 6. Generate real-time job portal links and roadmap.sh guides
        job_portals = get_job_search_portals(target_role, top_skills)
        roadmap_recs = get_roadmap_recommendations(target_role, missing_skills, report.target_areas)

        return JSONResponse(
            content={
                "status": "success",
                "target_role": target_role,
                "report": report.model_dump(),
                "job_portals": job_portals,
                "roadmap_recommendations": roadmap_recs,
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": str(e),
            },
        )
