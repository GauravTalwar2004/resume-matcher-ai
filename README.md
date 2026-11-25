# 🎯 NEXT MOVE GROW - Resume & Job Description Matcher Agent

An AI-powered ATS evaluation and career intelligence agent that analyzes resumes against target job descriptions, computes an objective multi-dimensional matching score, highlights key candidate positives, and provides concrete, prioritized target action items to bridge skill gaps.

---

## 🌟 Key Features

1. **📄 Multi-Format Resume Scanner**: Ingests resumes in PDF, DOCX, or plain text formats and extracts structured qualifications.
2. **💼 Job Description Analysis**: Evaluates core responsibilities, essential skills, preferred tooling, and cultural attributes.
3. **📊 Multi-Factor Match Score (0 - 100%)**:
   - Technical Skills (40% weight)
   - Experience & Domain Alignment (35% weight)
   - Education & Certifications (15% weight)
   - Soft Skills & Culture (10% weight)
4. **✅ Positives & Core Strengths**: Pinpoints direct candidate strengths that fulfill or exceed employer requirements.
5. **🎯 Target Gaps & Action Items**: Identifies missing skills, tools, or domain experience with priority severity (**High**, **Medium**, **Low**) and actionable steps to fix them.
6. **🏷️ ATS Keyword Optimization**: Visual comparison of keywords present vs. missing in the resume.
7. **✍️ Bullet Point Optimizer**: Transforms weak task statements into high-impact, quantified STAR-format resume bullets.
8. **💬 Recruiter Screen Defense**: Interview talking points to bridge gaps during hiring manager calls.

---

## 🏗️ Project Architecture

```
resume-matcher-agent/
│
├── core/
│   ├── __init__.py      # Package exports
│   ├── models.py        # Pydantic schemas for structured LLM evaluation
│   ├── parser.py        # PDF, DOCX, and text ingestion pipeline
│   └── matcher.py       # Agent engine supporting Gemini, OpenAI & Offline mode
│
├── samples/
│   ├── sample_resume.txt# Sample backend engineer resume
│   └── sample_jd.txt    # Sample senior cloud/backend job description
│
├── app.py               # Interactive Streamlit Web Dashboard
├── cli.py               # Command Line Interface (CLI) runner
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
└── README.md            # Documentation
```

---

## 🚀 Quickstart Guide

### 1. Install Dependencies
```bash
cd C:\Users\HP\.gemini\antigravity\scratch\resume-matcher-agent
pip install -r requirements.txt
```

### 2. Configure API Key
Create a `.env` file or export your Gemini API key:
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="your-gemini-api-key"
```
*(You can also paste the API key directly into the Streamlit sidebar UI at runtime, or use **Offline Demo Mode** to test without any API key).*

---

### 3. Run the Web Application
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser. You can click **"Load Sample Resume & JD"** in the sidebar to test immediately!

---

### 4. Run via Command Line (CLI)
You can evaluate resumes and save JSON reports directly from the terminal:

```bash
# Offline demo run
python cli.py -r samples/sample_resume.txt -j samples/sample_jd.txt -p offline -o report.json

# Live evaluation using Gemini
python cli.py -r path/to/my_resume.pdf -j path/to/job_desc.txt -p gemini
```
