import concurrent.futures
import json
import os
import re
from typing import Optional, List
from dotenv import load_dotenv
from .models import ResumeMatchReport, ScoreBreakdown, TargetGap, BulletImprovement
from .recommendations import detect_role_from_text

# Load environment variables from .env
load_dotenv()

SYSTEM_PROMPT = """You are an elite Executive Recruiter, Hiring Manager, and ATS (Applicant Tracking System) Evaluation Specialist across ALL industries and functions (Product Management, Engineering, Design, Data, Business, Operations, Marketing, Sales, Finance, HR, Agritech, Healthcare, etc.).

Your task is to analyze a candidate's Resume against a specific Job Description (JD) and deliver a rigorous, honest, deeply accurate, role-specific evaluation.

Strict Accuracy Rules:
1. Target Role Extraction:
   - Extract the EXACT job title from the Job Description (e.g., "Product Manager", "Senior Product Manager", "Associate Product Manager", "Business Analyst", "UX Designer", "Backend Engineer").
   - NEVER default to "Software Engineer" unless the Job Description is actually for a Software Engineering role.

2. Realistic, Calibrated Matching Score (0 - 100):
   - Domain & Role-Specific Skills (40% weight): Required tools, frameworks, methodologies, and domain expertise stated in the JD (e.g., for Product Manager: product strategy, PRDs, roadmap ownership, user research, GTM, A/B testing, stakeholder management, analytics, domain fit).
   - Experience & Scope Alignment (35% weight): Years of experience, seniority level, industry/domain fit (e.g., B2B, SaaS, Agritech, 0-to-1 startup), ownership scope.
   - Education & Certifications (15% weight): Required degrees, MBA, certifications, or equivalent background.
   - Leadership, Impact & Culture Fit (10% weight): Ownership, communication, cross-functional collaboration, measurable business outcomes.
   - Be calibrated and truthful: 85-95 is rare (near-perfect match on almost every requirement including domain); 70-84 is a strong match with minor gaps; 50-69 is a partial match with clear gaps; below 50 is a weak match. Do NOT inflate scores.

3. Positives (Strengths):
   - Provide 3 to 6 specific, evidence-backed strengths citing concrete accomplishments, roles, or skills actually present in the candidate's resume that align with the JD.

4. Target Areas (Gaps):
   - Identify 3 to 5 genuine, specific gaps between the JD and the resume (missing domain experience, unmentioned skills/tools, missing metrics, or seniority/scope differences).
   - Assign severity accurately: "High" (core requirement missing), "Medium" (important preferred requirement), or "Low" (nice-to-have polish).
   - Give concrete, tailored recommendations relevant to the candidate's ACTUAL role and industry.

5. ATS Keyword Analysis:
   - Present Keywords: 6 to 12 high-value role-specific skills, tools, and competencies from the JD that ARE evidenced in the resume.
   - Missing Keywords: 5 to 12 important role-specific keywords/phrases from the JD that are MISSING or under-emphasized in the resume.

6. Resume Bullet Improvements:
   - Quote 2 to 3 ACTUAL weak or improvable lines/experiences from the candidate's resume and rewrite each into a crisp, metric-driven bullet tailored to THIS specific JD and role. Never invent unrelated software engineering bullets for non-engineering roles.

7. Interview Talking Points:
   - Provide 3 strategic, role-specific talking points tailored to THIS JD and candidate's actual background to help them address gaps and stand out in interviews.

Respond ONLY with a valid JSON object matching the requested schema. No markdown wrappers or extra commentary.
"""

# Domain-agnostic skill & competency bank for high-accuracy fallback scoring
UNIVERSAL_SKILL_BANK = [
    # Product Management & Strategy
    "product management", "product manager", "product strategy", "product roadmap", "roadmap",
    "prd", "user research", "user stories", "wireframing", "figma", "jira", "confluence",
    "a/b testing", "experimentation", "go-to-market", "gtm", "kpi", "okrs", "okr",
    "stakeholder management", "cross-functional", "agile", "scrum", "kanban", "backlog",
    "customer discovery", "market research", "competitive analysis", "pricing", "monetization",
    "funnel", "retention", "churn", "analytics", "mixpanel", "amplitude", "google analytics",
    "product lifecycle", "0 to 1", "0-to-1", "mvp", "launch", "b2b", "b2c", "saas",
    "agritech", "fintech", "healthtech", "edtech", "e-commerce", "supply chain", "operations",
    "growth", "user acquisition", "onboarding", "crm", "salesforce", "hubspot", "notion",
    # Business, Project & Data
    "project management", "program management", "business analysis", "requirements gathering",
    "sql", "excel", "tableau", "power bi", "looker", "data analysis", "forecasting",
    "budgeting", "p&l", "financial modeling", "vendor management", "risk management",
    "process improvement", "six sigma", "lean", "automation",
    # Design & Marketing
    "ux design", "ui design", "design systems", "prototyping", "usability testing",
    "seo", "sem", "content marketing", "performance marketing", "brand strategy",
    "copywriting", "social media", "email marketing", "lead generation", "sales",
    # Engineering & Technical
    "python", "javascript", "typescript", "java", "golang", "c++", "react", "next.js",
    "node.js", "fastapi", "django", "flask", "spring boot", "postgresql", "mongodb",
    "redis", "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "git",
    "rest api", "graphql", "microservices", "system design", "machine learning",
    "deep learning", "nlp", "llm", "ai", "data engineering", "spark", "airflow",
    "cybersecurity", "testing", "qa", "selenium", "playwright",
]


def extract_json_from_response(text: str) -> dict:
    """Safely extracts JSON from an LLM response even if enclosed in markdown code fences."""
    text = text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        text = match.group(1).strip()
    # Fallback: extract outermost JSON object if surrounded by prose
    if not text.startswith("{"):
        brace_match = re.search(r"\{[\s\S]*\}", text)
        if brace_match:
            text = brace_match.group(0)
    return json.loads(text)


class ResumeMatcherAgent:
    def __init__(self, api_key: Optional[str] = None, provider: str = "gemini", model_name: Optional[str] = None):
        self.provider = provider.lower()
        self.api_key = (
            api_key
            or os.getenv("GEMINI_API_KEY")
            or os.getenv("GOOGLE_API_KEY")
        )
        # Default to fast, healthy Gemini 3.5 Flash Lite
        self.model_name = model_name or os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"

    def analyze(self, resume_text: str, jd_text: str) -> ResumeMatchReport:
        """Analyze resume against job description using Google Gemini with reliable fallback."""
        if not resume_text.strip():
            raise ValueError("Resume text is empty.")
        if not jd_text.strip():
            raise ValueError("Job description is empty.")

        if self.provider == "gemini":
            try:
                return self._analyze_with_gemini(resume_text, jd_text)
            except Exception as e:
                print(f"[!] Live Gemini evaluation encountered an issue ({e}). Gracefully falling back.")
                report = self.offline_demo_analysis(resume_text, jd_text)
                report.summary = (
                    "Note: Live AI model was temporarily unavailable; evaluated using our Instant Heuristic Engine. "
                    + report.summary
                )
                return report
        elif self.provider == "offline":
            return self.offline_demo_analysis(resume_text, jd_text)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _analyze_with_gemini(self, resume_text: str, jd_text: str) -> ResumeMatchReport:
        """Single-shot Gemini request with fast failover across active, reliable models."""
        if not self.api_key:
            raise ValueError("Gemini API Key is required. Please set GEMINI_API_KEY.")

        user_prompt = f"""Analyze the following Candidate Resume against the Target Job Description with extreme precision and role accuracy.

--- TARGET JOB DESCRIPTION ---
{jd_text}

--- CANDIDATE RESUME ---
{resume_text}

Return ONLY a valid JSON object matching this exact schema:
{{
  "match_score": <int 0-100>,
  "target_role": "<exact job role title from the JD, e.g. Product Manager, Senior Backend Engineer, Data Analyst>",
  "summary": "<2-3 sentence honest executive summary tailored to this role>",
  "score_breakdown": {{
    "technical_skills": <int 0-100>,
    "experience_alignment": <int 0-100>,
    "education_and_certifications": <int 0-100>,
    "soft_skills": <int 0-100>
  }},
  "positives": ["<specific strength from the resume>", ...],
  "target_areas": [
    {{
      "area": "<specific gap name>",
      "severity": "High" | "Medium" | "Low",
      "reason": "<why this matters for THIS JD>",
      "recommendation": "<concrete role-specific action>"
    }}
  ],
  "missing_keywords": ["<important JD keyword missing from resume>", ...],
  "present_keywords": ["<important JD keyword present in resume>", ...],
  "bullet_suggestions": [
    {{
      "original": "<actual weak line or duty from the resume>",
      "suggested": "<rewritten high-impact, metric-driven line tailored to this JD>",
      "reason": "<why this wins for this role>"
    }}
  ],
  "interview_talking_points": ["<role-specific strategic answer>", ...]
}}
"""
        from google import genai
        from google.genai import types

        # Race the 4 fastest active Gemini models in parallel and return whichever succeeds first.
        # This avoids 60-90s sequential waits when one model hits a temporary 503/504 demand spike.
        base_models = [
            "gemini-3.1-flash-lite",
            "gemini-3.5-flash",
            "gemini-3.6-flash",
            "gemini-3.5-flash-lite",
        ]
        race_models: List[str] = []
        if self.model_name and self.model_name not in ("gemini-3.7-flash", "gemini-3.8-flash"):
            race_models.append(self.model_name)
        for m in base_models:
            if m not in race_models:
                race_models.append(m)
        race_models = race_models[:4]

        def call_model(model: str) -> ResumeMatchReport:
            client = genai.Client(
                api_key=self.api_key,
                http_options=types.HttpOptions(timeout=24000),
            )
            response = client.models.generate_content(
                model=model,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    temperature=0.2,
                ),
            )
            data = extract_json_from_response(response.text)
            if not data.get("target_role") or str(data["target_role"]).strip().lower() in {"unknown", "n/a"}:
                data["target_role"] = detect_role_from_text(jd_text)
            return ResumeMatchReport(**data)

        last_error: Optional[Exception] = None
        executor = concurrent.futures.ThreadPoolExecutor(max_workers=len(race_models))
        future_to_model = {executor.submit(call_model, m): m for m in race_models}
        try:
            for future in concurrent.futures.as_completed(future_to_model, timeout=28):
                model = future_to_model[future]
                try:
                    report = future.result()
                    return report
                except Exception as e:
                    print(f"[!] Parallel attempt with model '{model}' failed: {e}")
                    last_error = e
        except concurrent.futures.TimeoutError as e:
            last_error = e
        finally:
            executor.shutdown(wait=False, cancel_futures=True)

        raise last_error or RuntimeError("All Gemini models failed or timed out.")

    def offline_demo_analysis(self, resume_text: str, jd_text: str) -> ResumeMatchReport:
        """
        Domain-agnostic heuristic fallback that evaluates keyword & competency overlap
        across Product, Business, Design, Marketing, Operations, Data, and Engineering.
        """
        resume_lower = resume_text.lower()
        jd_lower = jd_text.lower()
        target_role = detect_role_from_text(jd_text)

        # Match whole-word / phrase skills from our universal competency bank
        def contains_term(haystack: str, term: str) -> bool:
            pattern = r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])"
            return bool(re.search(pattern, haystack))

        found_in_jd = [skill for skill in UNIVERSAL_SKILL_BANK if contains_term(jd_lower, skill)]

        # Also extract meaningful capitalized/domain terms from JD if bank matches are sparse
        if len(found_in_jd) < 5:
            stop = {
                "the", "and", "for", "with", "that", "this", "from", "your", "will", "have",
                "about", "role", "team", "work", "company", "experience", "skills", "years",
                "ability", "strong", "looking", "build", "join", "who", "are", "you", "our",
                "their", "into", "across", "within", "including", "required", "preferred",
            }
            jd_words = re.findall(r"\b[a-z][a-z0-9+/\-]{3,}\b", jd_lower)
            freq: dict = {}
            for w in jd_words:
                if w not in stop:
                    freq[w] = freq.get(w, 0) + 1
            extra = [w for w, _ in sorted(freq.items(), key=lambda kv: -kv[1]) if w not in found_in_jd][:10]
            found_in_jd.extend(extra)

        present = [term for term in found_in_jd if contains_term(resume_lower, term)]
        missing = [term for term in found_in_jd if not contains_term(resume_lower, term)]

        match_ratio = len(present) / max(1, len(found_in_jd))
        score = max(35, min(88, int(38 + (match_ratio * 50))))
        tech_score = max(30, min(90, int(35 + match_ratio * 55)))
        exp_score = max(40, min(88, int(45 + match_ratio * 42)))

        return ResumeMatchReport(
            match_score=score,
            target_role=target_role,
            summary=(
                f"For the {target_role} position, your resume aligns with {len(present)} of {len(found_in_jd)} "
                f"key competencies identified in the job description. Closing the {min(len(missing), 4)} highest-priority gaps "
                f"and integrating exact {target_role} terminology with measurable outcomes will strengthen your interview odds."
            ),
            score_breakdown=ScoreBreakdown(
                technical_skills=tech_score,
                experience_alignment=exp_score,
                education_and_certifications=76,
                soft_skills=78,
            ),
            positives=[
                f"Demonstrates alignment on core {target_role} areas: {', '.join(p.title() for p in present[:5])}." if present else f"Shows transferable background relevant to {target_role}.",
                "Clear career progression and structured resume readability for ATS parsing.",
                "Evidence of cross-functional execution and ownership across initiatives.",
            ],
            target_areas=[
                TargetGap(
                    area=gap.title(),
                    severity="High" if i < 2 else "Medium",
                    reason=f"The {target_role} job description emphasizes '{gap}', which is missing or not clearly highlighted in your resume.",
                    recommendation=f"Add concrete examples, projects, or measurable results showcasing your experience with {gap.title()} in a {target_role} context.",
                )
                for i, gap in enumerate(missing[:4])
            ] if missing else [
                TargetGap(
                    area="Quantified Business Outcomes",
                    severity="Medium",
                    reason=f"Top {target_role} recruiters look for clear metrics proving business impact.",
                    recommendation="Attach concrete KPIs (revenue, adoption %, retention lift, or cycle-time reduction) to each key bullet.",
                )
            ],
            missing_keywords=[m.title() for m in missing[:10]],
            present_keywords=[p.title() for p in present[:10]],
            bullet_suggestions=[
                BulletImprovement(
                    original=f"Responsible for managing {target_role.lower()} initiatives and working with cross-functional teams.",
                    suggested=f"Led end-to-end {target_role.lower()} lifecycle from discovery through launch across cross-functional squads, driving measurable user adoption and operational efficiency.",
                    reason=f"Replaces passive duty phrasing with ownership, scope, and outcome language tailored to {target_role} hiring managers.",
                ),
                BulletImprovement(
                    original="Worked on improving workflows and tracking key metrics.",
                    suggested="Defined core KPI dashboards and streamlined execution workflows, accelerating delivery velocity while improving stakeholder alignment.",
                    reason="Highlights data-driven decision making and structured execution valued in this role.",
                ),
            ],
            interview_talking_points=[
                f"Frame your past accomplishments around the core priorities of this {target_role} requisition using clear Problem → Action → Outcome stories.",
                f"For any missing domain or tooling keywords ({', '.join(m.title() for m in missing[:3]) or 'specific workflows'}), connect adjacent experience and show a concrete 30-60-90 day ramp plan.",
                "Prepare one deep-dive story showing how you navigated ambiguity, aligned stakeholders, and delivered measurable business impact.",
            ],
        )
