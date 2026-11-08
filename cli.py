import argparse
import sys
import json
from pathlib import Path

# Ensure local modules can be imported regardless of execution directory
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from core.parser import extract_text
from core.matcher import ResumeMatcherAgent

def print_banner():
    print("=" * 70)
    print("        AI RESUME & JOB DESCRIPTION MATCHER AGENT")
    print("=" * 70)

def main():
    parser = argparse.ArgumentParser(description="Evaluate a Resume against a Job Description.")
    parser.add_argument("--resume", "-r", required=True, help="Path to resume file (.pdf, .docx, .txt)")
    parser.add_argument("--jd", "-j", required=True, help="Path to job description file (.txt, .md)")
    parser.add_argument("--provider", "-p", default="gemini", choices=["gemini", "offline"], help="AI Engine (gemini or offline)")
    parser.add_argument("--api-key", "-k", default=None, help="Gemini API Key (or set GEMINI_API_KEY)")
    parser.add_argument("--model", "-m", default="gemini-3.8-flash", help="Custom model name (e.g. gemini-3.8-flash)")
    parser.add_argument("--output", "-o", default=None, help="Optional path to save JSON report")

    args = parser.parse_args()

    resume_path = Path(args.resume)
    jd_path = Path(args.jd)

    if not resume_path.exists():
        print(f"Error: Resume file not found at {resume_path}", file=sys.stderr)
        sys.exit(1)
    if not jd_path.exists():
        print(f"Error: Job description file not found at {jd_path}", file=sys.stderr)
        sys.exit(1)

    print_banner()
    print(f"[*] Reading Resume: {resume_path.name}")
    resume_text = extract_text(resume_path.read_bytes(), resume_path.name)

    print(f"[*] Reading Job Description: {jd_path.name}")
    jd_text = extract_text(jd_path.read_bytes(), jd_path.name)

    print(f"[*] Initializing Agent with provider: {args.provider.upper()}...")
    agent = ResumeMatcherAgent(
        api_key=args.api_key,
        provider=args.provider,
        model_name=args.model
    )

    print("[*] Analyzing alignment, calculating match score, and identifying target gaps...")
    try:
        report = agent.analyze(resume_text, jd_text)
    except Exception as e:
        print(f"[!] Error during evaluation: {e}", file=sys.stderr)
        print("[!] Tip: You can test offline using `--provider offline`.", file=sys.stderr)
        sys.exit(1)

    print("\n" + "=" * 70)
    print(f"OVERALL MATCH SCORE: {report.match_score} / 100")
    print("=" * 70)
    print(f"\nExecutive Summary:\n{report.summary}\n")

    print("-" * 50)
    print("SCORE BREAKDOWN:")
    print(f"  - Technical Skills:             {report.score_breakdown.technical_skills}/100")
    print(f"  - Experience Alignment:         {report.score_breakdown.experience_alignment}/100")
    print(f"  - Education & Certifications:   {report.score_breakdown.education_and_certifications}/100")
    print(f"  - Soft Skills & Culture:        {report.score_breakdown.soft_skills}/100")

    print("\n" + "-" * 50)
    print("POSITIVES (Strong Match Areas):")
    for pos in report.positives:
        print(f"  [+] {pos}")

    print("\n" + "-" * 50)
    print("WHAT YOU SHOULD TARGET (Gaps & Action Items):")
    for gap in report.target_areas:
        print(f"  [!] [{gap.severity.upper()} PRIORITY] {gap.area}")
        print(f"      Reason: {gap.reason}")
        print(f"      Action: {gap.recommendation}\n")

    if report.missing_keywords:
        print("-" * 50)
        print("MISSING ATS KEYWORDS:")
        print("  " + ", ".join(report.missing_keywords))

    if report.bullet_suggestions:
        print("\n" + "-" * 50)
        print("SUGGESTED RESUME BULLET ENHANCEMENTS:")
        for i, bullet in enumerate(report.bullet_suggestions, 1):
            print(f"  {i}. BEFORE: {bullet.original}")
            print(f"     AFTER:  {bullet.suggested}")
            print(f"     WHY:    {bullet.reason}\n")

    if report.interview_talking_points:
        print("-" * 50)
        print("INTERVIEW PREPARATION STRATEGY:")
        for point in report.interview_talking_points:
            print(f"  [*] {point}")

    if args.output:
        out_path = Path(args.output)
        out_path.write_text(json.dumps(report.model_dump(), indent=2), encoding="utf-8")
        print(f"\n[SUCCESS] Saved complete report to: {out_path.resolve()}")

if __name__ == "__main__":
    main()
