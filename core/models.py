from typing import List
from pydantic import BaseModel, Field

class ScoreBreakdown(BaseModel):
    technical_skills: int = Field(description="Score from 0 to 100 for technical and role-specific skills match.")
    experience_alignment: int = Field(description="Score from 0 to 100 for relevant experience, seniority, and domain relevance.")
    education_and_certifications: int = Field(description="Score from 0 to 100 for degree, certifications, and required qualifications.")
    soft_skills: int = Field(description="Score from 0 to 100 for communication, leadership, and collaboration traits.")

class TargetGap(BaseModel):
    area: str = Field(description="Name of the skill, tool, experience, or credential that is missing or underdeveloped.")
    severity: str = Field(description="'High', 'Medium', or 'Low' priority depending on how essential it is to the job description.")
    reason: str = Field(description="Explanation of why this gap matters based on the job requirements.")
    recommendation: str = Field(description="Concrete action the candidate should take (e.g. project to build, certification, how to reword).")

class BulletImprovement(BaseModel):
    original: str = Field(description="Original bullet point or snippet from the resume (or general phrase).")
    suggested: str = Field(description="Rewritten, high-impact bullet point optimized for ATS and quantifiable business impact.")
    reason: str = Field(description="Explanation of why the suggested version performs better.")

class ResumeMatchReport(BaseModel):
    match_score: int = Field(description="Overall compatibility score from 0 to 100.")
    target_role: str = Field(default="Software Engineer", description="Inferred or extracted target job role.")
    summary: str = Field(description="Executive summary of the candidate's alignment with the job description (2-3 sentences).")
    score_breakdown: ScoreBreakdown = Field(description="Granular category scores.")
    positives: List[str] = Field(description="Key strengths, matching qualifications, and areas where candidate excels.")
    target_areas: List[TargetGap] = Field(description="Gaps, missing requirements, and specific areas the candidate should target.")
    missing_keywords: List[str] = Field(description="Important ATS keywords found in the job description that are absent from the resume.")
    present_keywords: List[str] = Field(description="Key skills and keywords successfully matched between resume and JD.")
    bullet_suggestions: List[BulletImprovement] = Field(description="Targeted suggestions for improving resume bullet points.")
    interview_talking_points: List[str] = Field(description="Talking points the candidate can use to bridge identified gaps during an interview.")
