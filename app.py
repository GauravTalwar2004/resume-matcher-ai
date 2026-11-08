import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# Ensure local modules can be imported regardless of execution directory
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

# Load .env variables
load_dotenv(APP_DIR / ".env")

import streamlit as st
import importlib
import core.matcher
importlib.reload(core.matcher)
from core.parser import extract_text
from core.matcher import ResumeMatcherAgent
from core.models import ResumeMatchReport

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="ResumeMatch AI • Next-Gen Career Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Ultra-Modern SaaS CSS Styling
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    * {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Main Container Padding */
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 3rem;
        max-width: 1250px;
    }

    /* Brand Header Gradient */
    .brand-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(99, 102, 241, 0.12);
        border: 1px solid rgba(99, 102, 241, 0.3);
        color: #818CF8;
        padding: 6px 14px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        margin-bottom: 12px;
    }

    .hero-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #FFFFFF 20%, #94A3B8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.15;
        margin-bottom: 10px;
    }

    .hero-subtitle {
        font-size: 1.1rem;
        color: #94A3B8;
        max-width: 750px;
        line-height: 1.6;
        margin-bottom: 25px;
    }

    /* Glass Cards */
    .glass-card {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        backdrop-filter: blur(12px);
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
        margin-bottom: 20px;
    }

    /* Score Hero Banner */
    .score-hero-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 36px 20px;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
    }
    .score-hero-high {
        background: radial-gradient(circle at 50% 30%, rgba(16, 185, 129, 0.25) 0%, rgba(15, 23, 42, 0.9) 70%);
        border: 1px solid rgba(52, 211, 153, 0.35);
        box-shadow: 0 0 50px rgba(16, 185, 129, 0.15);
    }
    .score-hero-mid {
        background: radial-gradient(circle at 50% 30%, rgba(245, 158, 11, 0.25) 0%, rgba(15, 23, 42, 0.9) 70%);
        border: 1px solid rgba(251, 191, 36, 0.35);
        box-shadow: 0 0 50px rgba(245, 158, 11, 0.15);
    }
    .score-hero-low {
        background: radial-gradient(circle at 50% 30%, rgba(239, 68, 68, 0.25) 0%, rgba(15, 23, 42, 0.9) 70%);
        border: 1px solid rgba(248, 113, 113, 0.35);
        box-shadow: 0 0 50px rgba(239, 68, 68, 0.15);
    }
    .score-number {
        font-size: 5rem;
        font-weight: 800;
        line-height: 1;
        letter-spacing: -0.03em;
        margin-bottom: 6px;
    }
    .score-number-high { color: #34D399; text-shadow: 0 0 30px rgba(52, 211, 153, 0.5); }
    .score-number-mid { color: #FBBF24; text-shadow: 0 0 30px rgba(251, 191, 36, 0.5); }
    .score-number-low { color: #F87171; text-shadow: 0 0 30px rgba(248, 113, 113, 0.5); }

    .score-verdict {
        font-size: 1.25rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    /* Metric Sub-cards */
    .metric-box {
        background: rgba(15, 23, 42, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
    }
    .metric-value {
        font-size: 1.9rem;
        font-weight: 800;
        color: #F8FAFC;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #94A3B8;
        font-weight: 600;
        margin-top: 4px;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }

    /* Severity Badges */
    .badge-high {
        background: rgba(239, 68, 68, 0.18);
        border: 1px solid rgba(239, 68, 68, 0.4);
        color: #F87171;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.75rem;
        letter-spacing: 0.05em;
    }
    .badge-medium {
        background: rgba(245, 158, 11, 0.18);
        border: 1px solid rgba(245, 158, 11, 0.4);
        color: #FBBF24;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.75rem;
        letter-spacing: 0.05em;
    }
    .badge-low {
        background: rgba(99, 102, 241, 0.18);
        border: 1px solid rgba(99, 102, 241, 0.4);
        color: #A5B4FC;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.75rem;
        letter-spacing: 0.05em;
    }

    /* Keyword Pills */
    .pill-missing {
        display: inline-block;
        background: rgba(239, 68, 68, 0.15);
        color: #FCA5A5;
        border: 1px solid rgba(239, 68, 68, 0.35);
        border-radius: 20px;
        padding: 6px 14px;
        margin: 4px 6px 4px 0;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .pill-present {
        display: inline-block;
        background: rgba(16, 185, 129, 0.15);
        color: #6EE7B7;
        border: 1px solid rgba(16, 185, 129, 0.35);
        border-radius: 20px;
        padding: 6px 14px;
        margin: 4px 6px 4px 0;
        font-size: 0.85rem;
        font-weight: 600;
    }

    /* Bullet Rewrites Card */
    .rewrite-card {
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 12px;
        padding: 18px 20px;
        margin-bottom: 16px;
    }

    /* Action Button Glow */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        padding: 14px 28px !important;
        border-radius: 12px !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.4) !important;
        transition: all 0.25s ease-in-out !important;
    }
    div.stButton > button:first-child:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 25px rgba(99, 102, 241, 0.6) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Check Server Environment API Key
server_gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
default_provider = "Gemini (Google)" if server_gemini_key else "Offline Demo Mode"

# Sidebar: Controls & Settings
with st.sidebar:
    st.markdown("### ⚙️ Engine Settings")
    
    # Engine status pill
    if server_gemini_key:
        st.success("🟢 Google Gemini AI Active")
    else:
        st.info("ℹ️ Running in Offline Mode (No key in .env)")

    provider_choice = st.selectbox(
        "AI Engine",
        options=["Google Gemini AI (Live Cloud)", "Offline Simulation Mode"],
        index=0 if server_gemini_key else 1,
        help="Google Gemini powers semantic analysis, matching score, and tailored bullet rewrites."
    )

    provider_key = "gemini" if "Gemini" in provider_choice else "offline"

    api_key = server_gemini_key
    selected_model = "gemini-3.8-flash"

    # Show key configuration only if user wants to override or if not preset in .env
    with st.expander("🔑 Gemini API Key & Model", expanded=(not bool(server_gemini_key))):
        if provider_key == "gemini":
            api_key = st.text_input(
                "Gemini API Key",
                type="password",
                value=server_gemini_key,
                help="Get your key from Google AI Studio (aistudio.google.com). For production, set GEMINI_API_KEY in .env.",
            )
            selected_model = st.selectbox(
                "Model",
                ["gemini-3.8-flash", "gemini-2.0-flash", "gemini-2.5-flash"],
                index=0,
            )
        else:
            st.caption("Offline heuristic evaluation active. No API key needed.")

# Initialize session state for text areas
if "resume_area" not in st.session_state:
    st.session_state["resume_area"] = ""
if "jd_area" not in st.session_state:
    st.session_state["jd_area"] = ""

# Hero Section
st.markdown('<div class="brand-badge">⚡ ResumeMatch AI • ATS Intelligence Engine</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Transform Your Resume Into An Interview Magnet</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-subtitle">Deep semantic matching, objective ATS scoring, identified skill gaps, and high-impact STAR resume bullet rewrites tailored to any role.</div>',
    unsafe_allow_html=True,
)

# Demo Scenarios Quick Loader
demo_col1, demo_col2, demo_col3 = st.columns([1.5, 1.2, 1.2])

with demo_col1:
    st.markdown("**💡 Try an Instant Demo Scenario:**")
with demo_col2:
    if st.button("☁️ Cloud & Backend Role", use_container_width=True):
        r_path = APP_DIR / "samples" / "sample_resume.txt"
        j_path = APP_DIR / "samples" / "sample_jd.txt"
        if r_path.exists() and j_path.exists():
            st.session_state["resume_area"] = r_path.read_text(encoding="utf-8")
            st.session_state["jd_area"] = j_path.read_text(encoding="utf-8")
            st.rerun()
with demo_col3:
    if st.button("💻 Frontend Architect Role", use_container_width=True):
        r_path = APP_DIR / "samples" / "sample_resume_frontend.txt"
        j_path = APP_DIR / "samples" / "sample_jd_frontend.txt"
        if r_path.exists() and j_path.exists():
            st.session_state["resume_area"] = r_path.read_text(encoding="utf-8")
            st.session_state["jd_area"] = j_path.read_text(encoding="utf-8")
            st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# Adaptive height: compact once analyzed so results are immediately visible
box_height = 200 if "latest_report" in st.session_state else 290

# 2-Column Inputs with Modern Upload Cards
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📄 1. Candidate Resume")
    resume_file = st.file_uploader(
        "Upload PDF, Word (DOCX), or Text file",
        type=["pdf", "docx", "txt"],
        key="resume_uploader",
    )
    if resume_file is not None:
        try:
            extracted_resume = extract_text(resume_file.getvalue(), resume_file.name)
            st.session_state["resume_area"] = extracted_resume
            st.success(f"✓ Parsed {len(extracted_resume.split())} words from {resume_file.name}")
        except Exception as e:
            st.error(f"Error parsing resume: {e}")

    resume_text = st.text_area(
        "Resume Text",
        height=box_height,
        placeholder="Paste plain resume text or upload your document above...",
        key="resume_area",
    )

with col2:
    st.markdown("### 💼 2. Target Job Description")
    jd_file = st.file_uploader(
        "Upload Job Posting Document (Optional)",
        type=["txt", "pdf", "docx"],
        key="jd_uploader",
    )
    if jd_file is not None:
        try:
            extracted_jd = extract_text(jd_file.getvalue(), jd_file.name)
            st.session_state["jd_area"] = extracted_jd
            st.success(f"✓ Parsed {len(extracted_jd.split())} words from {jd_file.name}")
        except Exception as e:
            st.error(f"Error parsing job description: {e}")

    jd_text = st.text_area(
        "Job Description Text",
        height=box_height,
        placeholder="Paste the employer's job requirements, technologies, and responsibilities here...",
        key="jd_area",
    )

# Prominent Action Button
st.markdown("<br>", unsafe_allow_html=True)
analyze_btn = st.button("🚀 Analyze Compatibility & Generate Action Plan", type="primary", use_container_width=True)

if analyze_btn:
    if not resume_text.strip():
        st.warning("⚠️ Please provide or upload a candidate resume to analyze.")
    elif not jd_text.strip():
        st.warning("⚠️ Please provide a target job description to match against.")
    elif provider_key != "offline" and not api_key:
        st.warning("⚠️ Please provide an API key in the sidebar or switch to Offline Demo Mode.")
    else:
        with st.spinner("🤖 AI Agent is scanning qualifications, computing weights, and synthesizing targets..."):
            try:
                agent = ResumeMatcherAgent(
                    api_key=api_key,
                    provider=provider_key,
                    model_name=selected_model,
                )
                report: ResumeMatchReport = agent.analyze(resume_text, jd_text)
                st.session_state["latest_report"] = report
                st.toast(f"🎉 Evaluation Complete! Score: {report.match_score}%", icon="🎯")
            except Exception as e:
                st.error(f"❌ Analysis failed: {e}")

# Render Evaluation Report
if "latest_report" in st.session_state:
    report: ResumeMatchReport = st.session_state["latest_report"]
    score = report.match_score

    # Visual Alert Bar informing the user that results are ready below
    st.markdown(
        f"""
        <div style="background: rgba(99, 102, 241, 0.15); border: 1px solid #6366F1; border-radius: 12px; padding: 14px 20px; margin: 16px 0; display: flex; align-items: center; justify-content: space-between;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.5rem;">🎉</span>
                <span style="color: #FFFFFF; font-weight: 700; font-size: 1.05rem;">
                    Evaluation Ready! Compatibility Score: <span style="color: #34D399; font-size: 1.2rem;">{score}%</span>
                </span>
            </div>
            <a href="#results-section" style="background: #6366F1; color: white; padding: 8px 18px; border-radius: 8px; text-decoration: none; font-weight: 700; font-size: 0.9rem; box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);">
                👇 Jump Straight to Score & Gaps
            </a>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Smooth auto-scroll to results via JavaScript
    import streamlit.components.v1 as components
    components.html(
        """
        <script>
            setTimeout(() => {
                const target = window.parent.document.getElementById('results-section');
                if (target) {
                    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            }, 150);
        </script>
        """,
        height=0,
        width=0,
    )

    st.markdown('<div id="results-section"></div>', unsafe_allow_html=True)
    st.markdown("<hr style='margin: 8px 0 20px 0; border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)

    # Determine Verdict Style
    if score >= 75:
        score_theme = "score-hero-high"
        num_theme = "score-number-high"
        verdict_text = "🔥 Strong Alignment • High Interview Call Rate"
    elif score >= 50:
        score_theme = "score-hero-mid"
        num_theme = "score-number-mid"
        verdict_text = "⚡ Moderate Fit • Actionable Skill Gaps Identified"
    else:
        score_theme = "score-hero-low"
        num_theme = "score-number-low"
        verdict_text = "⚠️ Low Match • Requires Strategic Resume Restructuring"

    # Hero Scorecard
    st.markdown(
        f"""
        <div class="score-hero-container {score_theme}">
            <div style="color: #94A3B8; font-size: 0.85rem; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 14px;">
                📊 Executive Evaluation Dashboard
            </div>
            <div class="score-number {num_theme}">{score}%</div>
            <div class="score-verdict">{verdict_text}</div>
            <p style="color: #CBD5E1; max-width: 800px; font-size: 1.05rem; margin-top: 10px; line-height: 1.6;">
                {report.summary}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 4-Metric Grid
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-value">{report.score_breakdown.technical_skills}%</div>
                <div class="metric-label">Technical Skills</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-value">{report.score_breakdown.experience_alignment}%</div>
                <div class="metric-label">Experience & Domain</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-value">{report.score_breakdown.education_and_certifications}%</div>
                <div class="metric-label">Education & Certs</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-value">{report.score_breakdown.soft_skills}%</div>
                <div class="metric-label">Leadership & Soft Skills</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Interactive Tab Panels
    tab_targets, tab_positives, tab_keywords, tab_bullets, tab_interview, tab_export = st.tabs([
        "🎯 What to Target (Gaps)",
        "🌟 Core Strengths & Overlaps",
        "🏷️ ATS Keyword Radar",
        "✍️ STAR Resume Bullet Rewriter",
        "🎙️ Recruiter Screen Defense",
        "📥 1-Click Export",
    ])

    # Tab 1: Targeted Skill Gaps
    with tab_targets:
        st.markdown("### Critical Gaps You Must Address")
        st.caption("Prioritized action items to close the delta between your resume and the employer's expectations.")
        for gap in report.target_areas:
            badge_class = f"badge-{gap.severity.lower()}"
            st.markdown(
                f"""
                <div class="glass-card" style="border-left: 4px solid #6366F1;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                        <h4 style="margin: 0; color: #FFFFFF;">{gap.area}</h4>
                        <span class="{badge_class}">{gap.severity.upper()} PRIORITY</span>
                    </div>
                    <p style="color: #94A3B8; margin-bottom: 10px; font-size: 0.95rem;">
                        <strong>Why Recruiters Care:</strong> {gap.reason}
                    </p>
                    <div style="background: rgba(99, 102, 241, 0.1); border-radius: 8px; padding: 10px 14px; border: 1px solid rgba(99, 102, 241, 0.25);">
                        <span style="color: #A5B4FC; font-weight: 700;">Actionable Step:</span>
                        <span style="color: #E2E8F0;"> {gap.recommendation}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Tab 2: Core Strengths
    with tab_positives:
        st.markdown("### Your High-Impact Alignment Points")
        st.caption("Key areas where your background directly satisfies or surpasses the job requirements.")
        for pos in report.positives:
            st.markdown(
                f"""
                <div class="glass-card" style="border-left: 4px solid #10B981; padding: 16px 20px;">
                    <div style="display: flex; align-items: center; gap: 12px;">
                        <span style="color: #34D399; font-size: 1.3rem;">✓</span>
                        <span style="color: #F1F5F9; font-weight: 500; font-size: 1rem;">{pos}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Tab 3: ATS Keywords
    with tab_keywords:
        st.markdown("### Applicant Tracking System (ATS) Keyword Coverage")
        st.caption("ATS bots scan resumes for exact keyword matches. Incorporate missing keywords into your bullet points.")

        k_col1, k_col2 = st.columns(2)
        with k_col1:
            st.markdown("#### ❌ Missing From Resume (Add These)")
            if report.missing_keywords:
                pills_html = "".join([f'<span class="pill-missing">{k}</span>' for k in report.missing_keywords])
                st.markdown(pills_html, unsafe_allow_html=True)
            else:
                st.success("Great job! No major missing keywords detected.")

        with k_col2:
            st.markdown("#### ✅ Matched Keywords (Already Present)")
            if report.present_keywords:
                pills_present_html = "".join([f'<span class="pill-present">{k}</span>' for k in report.present_keywords])
                st.markdown(pills_present_html, unsafe_allow_html=True)
            else:
                st.info("No matching keywords detected.")

    # Tab 4: Resume Bullet Rewrites
    with tab_bullets:
        st.markdown("### STAR-Format Resume Bullet Rewrites")
        st.caption("Transform basic duty descriptions into metric-driven accomplishments using the Situation-Task-Action-Result format.")

        for idx, bullet in enumerate(report.bullet_suggestions, 1):
            st.markdown(
                f"""
                <div class="rewrite-card">
                    <div style="font-weight: 700; color: #818CF8; font-size: 0.85rem; margin-bottom: 8px;">EXAMPLE #{idx}</div>
                    <div style="margin-bottom: 10px;">
                        <span style="color: #EF4444; font-weight: 700;">Original:</span>
                        <span style="color: #94A3B8; text-decoration: line-through;"> {bullet.original}</span>
                    </div>
                    <div style="background: rgba(16, 185, 129, 0.1); border-left: 3px solid #10B981; padding: 10px 14px; border-radius: 6px; margin-bottom: 10px;">
                        <span style="color: #34D399; font-weight: 700;">High-Impact Rewrite:</span>
                        <span style="color: #FFFFFF; font-weight: 600;"> {bullet.suggested}</span>
                    </div>
                    <div style="font-size: 0.85rem; color: #64748B;">
                        <strong>Recruiter Rationale:</strong> {bullet.reason}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Tab 5: Interview Defense
    with tab_interview:
        st.markdown("### Recruiter Screen Defense Strategy")
        st.caption("How to pivot and answer tough questions regarding missing requirements with authority.")
        for idx, point in enumerate(report.interview_talking_points, 1):
            st.markdown(
                f"""
                <div class="glass-card" style="border-left: 4px solid #818CF8; padding: 18px 22px;">
                    <div style="font-weight: 700; color: #A5B4FC; margin-bottom: 4px;">Talking Strategy #{idx}</div>
                    <div style="color: #F8FAFC; font-size: 1rem; line-height: 1.6;">"{point}"</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Tab 6: 1-Click Export
    with tab_export:
        st.markdown("### Export Full Evaluation")
        st.caption("Download your evaluation report for offline review or client presentations.")

        bullets_md = "\n".join([f"- **Original:** {b.original}\n  **Rewrite:** {b.suggested}\n  **Why:** {b.reason}" for b in report.bullet_suggestions])
        positives_md = "\n".join(['- ' + p for p in report.positives])
        targets_md = "\n".join([f"- **[{g.severity}] {g.area}**: {g.recommendation} (*Reason: {g.reason}*)" for g in report.target_areas])
        missing_kw = ', '.join(report.missing_keywords)

        report_md = f"""# AI Resume & Job Fit Evaluation Report
**Overall Match Score:** {report.match_score}/100

## Executive Summary
{report.summary}

## Category Breakdown
- Technical Skills: {report.score_breakdown.technical_skills}/100
- Experience Alignment: {report.score_breakdown.experience_alignment}/100
- Education & Certifications: {report.score_breakdown.education_and_certifications}/100
- Soft Skills: {report.score_breakdown.soft_skills}/100

## Strengths & Positives
{positives_md}

## Targeted Areas (Gaps)
{targets_md}

## ATS Missing Keywords
{missing_kw}

## Resume Bullet Rewrites
{bullets_md}
"""
        json_str = json.dumps(report.model_dump(), indent=2)

        exp_c1, exp_c2 = st.columns(2)
        with exp_c1:
            st.download_button(
                "📥 Download Markdown Report (.md)",
                data=report_md,
                file_name="resume_match_report.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with exp_c2:
            st.download_button(
                "📥 Download JSON Data (.json)",
                data=json_str,
                file_name="resume_match_report.json",
                mime="application/json",
                use_container_width=True,
            )
