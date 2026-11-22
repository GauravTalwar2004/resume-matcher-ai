import os
import sys
import json
import base64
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
from core.recommendations import (
    get_job_search_portals,
    get_roadmap_recommendations,
    detect_role_from_text,
)

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="Next Move AI • Smart Resume Matcher & Career Launcher",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Load Next Move AI Logo as Base64 for Crisp Embedding
LOGO_PATH = APP_DIR / "assets" / "logo.png"
logo_base64 = ""
if LOGO_PATH.exists():
    with open(LOGO_PATH, "rb") as f:
        logo_base64 = base64.b64encode(f.read()).decode("utf-8")

# ─── NEXT MOVE AI DESIGN SYSTEM (REFINED FONT SIZES & HIGH-END SAAS PALETTE) ─
st.markdown(
    """
    <style>
    /* Google Fonts: Outfit (Display & Headings) + Plus Jakarta Sans (UI & Body) + Space Grotesk (Stats) */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800;900&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

    /* Global Body Typography (Compact, Clean 14px Scale) */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #0F172A;
        letter-spacing: -0.01em;
        font-size: 14px;
    }

    /* Headings Scale (Outfit - Modern & Proportional) */
    h1, h2, h3, h4, .hero-title, .score-verdict, .brand-badge, .tab-label {
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif !important;
        letter-spacing: -0.02em;
    }

    h1 {
        font-size: 1.85rem !important;
        font-weight: 800 !important;
        line-height: 1.2 !important;
    }
    h2 {
        font-size: 1.35rem !important;
        font-weight: 800 !important;
        line-height: 1.25 !important;
    }
    h3 {
        font-size: 1.05rem !important;
        font-weight: 800 !important;
        line-height: 1.3 !important;
        color: #0F172A !important;
        margin-top: 0 !important;
        margin-bottom: 8px !important;
    }
    h4 {
        font-size: 0.95rem !important;
        font-weight: 800 !important;
        line-height: 1.35 !important;
        color: #0F172A !important;
    }

    /* Streamlit Captions & Subtitles */
    [data-testid="stCaptionContainer"] {
        font-size: 0.84rem !important;
        color: #64748B !important;
        line-height: 1.45 !important;
        margin-top: -4px !important;
        margin-bottom: 12px !important;
    }

    /* Form Labels */
    label, [data-testid="stWidgetLabel"] p {
        font-size: 0.85rem !important;
        font-weight: 700 !important;
        color: #334155 !important;
    }

    /* Stats & Score Typography (Space Grotesk) */
    .score-number, .metric-value, .stat-pill {
        font-family: 'Space Grotesk', 'Outfit', sans-serif !important;
        font-feature-settings: "tnum" 1, "zero" 1;
    }

    /* ── High-End Next Move AI Ambient Aurora Canvas ── */
    .stApp {
        background-color: #F8FAFD !important;
        background-image:
            /* High-precision micro dot grid (subtle tech texture) */
            radial-gradient(rgba(0, 82, 255, 0.08) 1.2px, transparent 1.2px),
            /* Top-center electric glow */
            radial-gradient(circle at 50% -10%, rgba(99, 102, 241, 0.16) 0%, transparent 60%),
            /* Top-right vibrant violet orb */
            radial-gradient(circle at 92% 15%, rgba(124, 58, 237, 0.14) 0%, transparent 45%),
            /* Top-left electric blue aura */
            radial-gradient(circle at 8% 25%, rgba(0, 102, 255, 0.12) 0%, transparent 45%),
            /* Mid-page subtle cyan accent */
            radial-gradient(circle at 80% 65%, rgba(14, 165, 233, 0.10) 0%, transparent 50%),
            /* Bottom-left royal glow */
            radial-gradient(circle at 15% 85%, rgba(59, 130, 246, 0.10) 0%, transparent 50%),
            /* Smooth base gradient */
            linear-gradient(180deg, #FAFDFE 0%, #F1F6FD 40%, #EEF4FC 100%) !important;
        background-size: 26px 26px, 100% 100%, 100% 100%, 100% 100%, 100% 100%, 100% 100%, 100% 100% !important;
        background-attachment: fixed !important;
        min-height: 100vh;
    }

    /* Ambient Floating Luminous Light Flares with Breathing Animation */
    .stApp::before {
        content: '';
        position: fixed;
        top: -120px;
        right: -80px;
        width: 650px;
        height: 650px;
        background: radial-gradient(circle, rgba(124, 58, 237, 0.15) 0%, rgba(0, 82, 255, 0.08) 45%, transparent 70%);
        border-radius: 50%;
        filter: blur(40px);
        pointer-events: none;
        z-index: 0;
        animation: pulseOrb 12s ease-in-out infinite alternate;
    }
    .stApp::after {
        content: '';
        position: fixed;
        bottom: -150px;
        left: -100px;
        width: 680px;
        height: 680px;
        background: radial-gradient(circle, rgba(14, 165, 233, 0.14) 0%, rgba(99, 102, 241, 0.06) 45%, transparent 70%);
        border-radius: 50%;
        filter: blur(45px);
        pointer-events: none;
        z-index: 0;
        animation: pulseOrbSlow 16s ease-in-out infinite alternate;
    }

    @keyframes pulseOrb {
        0% { transform: scale(1) translate(0, 0); opacity: 0.85; }
        50% { transform: scale(1.08) translate(-20px, 25px); opacity: 1; }
        100% { transform: scale(0.96) translate(15px, -15px); opacity: 0.85; }
    }

    @keyframes pulseOrbSlow {
        0% { transform: scale(1) translate(0, 0); opacity: 0.8; }
        50% { transform: scale(1.06) translate(25px, -20px); opacity: 0.95; }
        100% { transform: scale(0.94) translate(-15px, 15px); opacity: 0.8; }
    }

    /* Main Container Padding (Clean & Compact) */
    .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 3.5rem !important;
        max-width: 1140px !important;
        position: relative;
        z-index: 1;
    }

    /* ── Logo & Brand Header ── */
    .logo-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        margin-bottom: 8px;
        position: relative;
    }
    .logo-container::before {
        content: '';
        position: absolute;
        width: 260px;
        height: 110px;
        background: radial-gradient(ellipse at center, rgba(0, 102, 255, 0.16) 0%, rgba(124, 58, 237, 0.10) 50%, transparent 75%);
        filter: blur(24px);
        z-index: 0;
        pointer-events: none;
    }
    .logo-img {
        width: 185px;
        height: auto;
        filter: drop-shadow(0 8px 20px rgba(0, 102, 255, 0.16));
        transition: transform 0.25s ease;
        position: relative;
        z-index: 1;
    }
    .logo-img:hover {
        transform: scale(1.025);
    }

    /* ── Header Badge ── */
    .brand-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.96) 0%, rgba(238, 242, 255, 0.90) 100%);
        border: 1.5px solid rgba(0, 82, 255, 0.28);
        color: #1D4ED8;
        padding: 6px 18px;
        border-radius: 9999px;
        font-size: 0.76rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 12px;
        box-shadow: 0 4px 16px -2px rgba(0, 82, 255, 0.16), inset 0 1px 1px #FFFFFF;
        backdrop-filter: blur(12px);
    }

    /* ── Hero Title & Subtitle with Clean Proportions ── */
    .hero-title {
        font-size: 2.25rem;
        font-weight: 900;
        background: linear-gradient(135deg, #0A192F 0%, #1E3A8A 50%, #0F172A 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.2;
        margin-bottom: 10px;
        letter-spacing: -0.03em;
        text-align: center;
    }

    .gradient-text {
        background: linear-gradient(135deg, #0052FF 0%, #6366F1 50%, #7C3AED 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        display: inline;
    }

    .hero-subtitle {
        font-size: 0.98rem;
        color: #475569;
        max-width: 740px;
        line-height: 1.6;
        margin: 0 auto 16px auto;
        font-weight: 500;
        text-align: center;
    }

    /* Hero feature highlights bar */
    .hero-feature-pills {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 8px;
        margin-bottom: 22px;
    }
    .hero-pill {
        background: rgba(255, 255, 255, 0.88);
        border: 1px solid rgba(207, 226, 254, 0.95);
        color: #1E3A8A;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 5px 14px;
        border-radius: 9999px;
        backdrop-filter: blur(10px);
        box-shadow: 0 2px 8px rgba(29, 78, 216, 0.05);
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Step badges for input columns */
    .step-badge {
        display: inline-block;
        font-size: 0.65rem;
        font-weight: 900;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 3px 8px;
        border-radius: 6px;
        margin-right: 6px;
        vertical-align: middle;
        font-family: 'Space Grotesk', sans-serif;
    }
    .step-blue {
        background: #DBEAFE;
        color: #1D4ED8;
        border: 1px solid #93C5FD;
    }
    .step-purple {
        background: #EDE9FE;
        color: #6D28D9;
        border: 1px solid #C4B5FD;
    }

    /* ── Demo Sample Bar ── */
    .demo-bar-container {
        background: rgba(255, 255, 255, 0.85);
        border: 1px solid #CFE2FE;
        border-radius: 14px;
        padding: 10px 18px;
        margin-bottom: 24px;
        box-shadow: 0 3px 12px rgba(29, 78, 216, 0.04);
        backdrop-filter: blur(10px);
    }

    /* ── Input Card Boxes ── */
    .input-card-box {
        background: rgba(255, 255, 255, 0.92);
        border: 1.5px solid rgba(207, 226, 254, 0.85);
        border-radius: 18px;
        padding: 20px 22px;
        backdrop-filter: blur(14px);
        box-shadow: 0 8px 26px -4px rgba(29, 78, 216, 0.06), 0 2px 6px rgba(0, 0, 0, 0.02);
        margin-bottom: 14px;
        transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
    }
    .input-card-box:hover {
        background: #FFFFFF;
        border-color: #3B82F6;
        transform: translateY(-2px);
        box-shadow: 0 14px 34px -4px rgba(29, 78, 216, 0.12);
    }

    /* ── Crisp White Frosted Glass Cards ── */
    .glass-card {
        background: rgba(255, 255, 255, 0.94);
        border: 1px solid rgba(214, 228, 249, 0.88);
        border-radius: 16px;
        padding: 18px 22px;
        backdrop-filter: blur(16px);
        box-shadow: 0 8px 24px -4px rgba(29, 78, 216, 0.06), 0 2px 4px rgba(0, 0, 0, 0.02);
        margin-bottom: 14px;
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    }
    .glass-card:hover {
        background: #FFFFFF;
        border-color: rgba(124, 58, 237, 0.35);
        box-shadow: 0 12px 30px -4px rgba(37, 99, 235, 0.12);
        transform: translateY(-2px);
    }

    /* ── Score Hero Card (Compact, High-Impact) ── */
    .score-hero-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 34px 24px;
        border-radius: 22px;
        text-align: center;
        margin-top: 8px;
        margin-bottom: 22px;
        position: relative;
        overflow: hidden;
        background: #FFFFFF;
        box-shadow: 0 14px 38px -8px rgba(29, 78, 216, 0.12), 0 2px 6px rgba(0, 0, 0, 0.03);
    }
    .score-hero-high {
        border: 2px solid #10B981;
        background: radial-gradient(circle at 50% 10%, rgba(16, 185, 129, 0.08) 0%, #FFFFFF 70%);
    }
    .score-hero-mid {
        border: 2px solid #F59E0B;
        background: radial-gradient(circle at 50% 10%, rgba(245, 158, 11, 0.08) 0%, #FFFFFF 70%);
    }
    .score-hero-low {
        border: 2px solid #EF4444;
        background: radial-gradient(circle at 50% 10%, rgba(239, 68, 68, 0.08) 0%, #FFFFFF 70%);
    }

    .score-number {
        font-size: 3.8rem;
        font-weight: 900;
        line-height: 1;
        letter-spacing: -0.04em;
        margin-bottom: 6px;
    }
    .score-number-high { color: #059669; }
    .score-number-mid  { color: #D97706; }
    .score-number-low  { color: #DC2626; }

    .score-verdict {
        font-size: 1.08rem;
        font-weight: 800;
        letter-spacing: -0.01em;
        margin-bottom: 8px;
        color: #0F172A;
    }

    /* ── 4-Metric Grid Boxes (Clean, KPI-Style with Progress Bars) ── */
    .metric-box {
        background: rgba(255, 255, 255, 0.94);
        border: 1.5px solid #CFE2FE;
        border-radius: 16px;
        padding: 16px 16px 14px 16px;
        box-shadow: 0 4px 18px -2px rgba(29, 78, 216, 0.06);
        transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
        margin-bottom: 8px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        backdrop-filter: blur(12px);
    }
    .metric-box:hover {
        border-color: #7C3AED;
        transform: translateY(-2px);
        box-shadow: 0 10px 26px -2px rgba(124, 58, 237, 0.16);
        background: #FFFFFF;
    }
    .metric-value {
        font-size: 1.85rem;
        font-weight: 900;
        color: #0F172A;
        line-height: 1;
        margin: 4px 0 6px 0;
    }
    .metric-label {
        font-family: 'Outfit', sans-serif !important;
        font-size: 0.74rem;
        color: #64748B;
        font-weight: 800;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }
    .metric-progress-bg {
        width: 100%;
        height: 6px;
        background: #F1F5F9;
        border-radius: 9999px;
        overflow: hidden;
        margin-top: 8px;
    }
    .metric-progress-fill {
        height: 100%;
        border-radius: 9999px;
        transition: width 0.8s cubic-bezier(0.16, 1, 0.3, 1);
    }

    /* Pulsating Beacon Dot for Live Portals */
    .pulse-dot {
        display: inline-block;
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: #10B981;
        margin-right: 5px;
        box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
        animation: beaconPulse 1.8s infinite;
        vertical-align: middle;
    }
    @keyframes beaconPulse {
        0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
        70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
        100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }

    /* ── Priority Badges ── */
    .badge-high {
        background: #FEE2E2;
        border: 1px solid #FCA5A5;
        color: #B91C1C;
        padding: 3px 10px;
        border-radius: 9999px;
        font-weight: 800;
        font-size: 0.68rem;
        letter-spacing: 0.06em;
    }
    .badge-medium {
        background: #FEF3C7;
        border: 1px solid #FCD34D;
        color: #B45309;
        padding: 3px 10px;
        border-radius: 9999px;
        font-weight: 800;
        font-size: 0.68rem;
        letter-spacing: 0.06em;
    }
    .badge-low {
        background: #DBEAFE;
        border: 1px solid #93C5FD;
        color: #1D4ED8;
        padding: 3px 10px;
        border-radius: 9999px;
        font-weight: 800;
        font-size: 0.68rem;
        letter-spacing: 0.06em;
    }

    /* ── Keyword Tag Pills ── */
    .pill-missing {
        display: inline-block;
        background: #FEE2E2;
        color: #991B1B;
        border: 1px solid #F87171;
        border-radius: 9999px;
        padding: 5px 14px;
        margin: 3px 5px 5px 0;
        font-size: 0.78rem;
        font-weight: 700;
    }
    .pill-present {
        display: inline-block;
        background: #DCFCE7;
        color: #166534;
        border: 1px solid #4ADE80;
        border-radius: 9999px;
        padding: 5px 14px;
        margin: 3px 5px 5px 0;
        font-size: 0.78rem;
        font-weight: 700;
    }

    /* ── Resume Rewrite Cards ── */
    .rewrite-card {
        background: #FFFFFF;
        border: 1px solid #CFE2FE;
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 4px 16px -2px rgba(29, 78, 216, 0.05);
        transition: border-color 0.2s ease;
    }
    .rewrite-card:hover {
        border-color: #7C3AED;
    }

    /* ── Action Buttons with Signature Logo Gradient (Blue -> Violet) ── */
    div.stButton > button:first-child {
        font-family: 'Outfit', sans-serif !important;
        background: linear-gradient(135deg, #0052FF 0%, #2563EB 50%, #7C3AED 100%) !important;
        color: #FFFFFF !important;
        font-weight: 800 !important;
        font-size: 0.98rem !important;
        padding: 13px 30px !important;
        border-radius: 12px !important;
        border: none !important;
        box-shadow: 0 8px 24px rgba(37, 99, 235, 0.32) !important;
        transition: all 0.22s ease-in-out !important;
        letter-spacing: -0.01em !important;
    }
    div.stButton > button:first-child:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 30px rgba(124, 58, 237, 0.45) !important;
    }

    /* Secondary scenario buttons */
    div.stButton > button {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background: #FFFFFF !important;
        color: #1E40AF !important;
        border: 1px solid #CFE2FE !important;
        font-weight: 700 !important;
        font-size: 0.82rem !important;
        border-radius: 10px !important;
        padding: 8px 14px !important;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.05) !important;
    }
    div.stButton > button:hover {
        background: #F0F7FF !important;
        border-color: #2563EB !important;
        color: #1D4ED8 !important;
    }

    /* ── Modern Tabs Layout ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px !important;
        background: #E5EFFB !important;
        border-radius: 12px !important;
        padding: 5px !important;
        border: 1px solid #CFE2FE !important;
        margin-top: 22px !important;
        margin-bottom: 18px !important;
    }
    .stTabs [data-baseweb="tab"] {
        font-family: 'Outfit', sans-serif !important;
        border-radius: 8px !important;
        padding: 8px 16px !important;
        color: #475569 !important;
        font-weight: 700 !important;
        font-size: 0.84rem !important;
        letter-spacing: 0.01em !important;
    }
    .stTabs [aria-selected="true"] {
        background: #FFFFFF !important;
        color: #1D4ED8 !important;
        font-weight: 800 !important;
        box-shadow: 0 3px 10px rgba(29, 78, 216, 0.12) !important;
    }

    /* ── Inputs & Textareas ── */
    .stTextArea textarea {
        background: #FFFFFF !important;
        border: 1.5px solid #CFE2FE !important;
        border-radius: 12px !important;
        color: #0F172A !important;
        font-size: 0.88rem !important;
        padding: 12px 14px !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.02) !important;
        line-height: 1.55 !important;
    }
    .stTextArea textarea:focus {
        border-color: #2563EB !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.16) !important;
    }

    /* File uploader container */
    [data-testid="stFileUploader"] {
        background: #FFFFFF !important;
        border: 2px dashed #93C5FD !important;
        border-radius: 12px !important;
        padding: 10px 14px !important;
        margin-bottom: 10px !important;
        box-shadow: 0 2px 6px rgba(0,0,0,0.02) !important;
    }

    /* ── Sidebar Styling ── */
    section[data-testid="stSidebar"] {
        background: #FFFFFF !important;
        border-right: 1px solid #CFE2FE !important;
        box-shadow: 4px 0 24px rgba(29, 78, 216, 0.05) !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        font-family: 'Outfit', sans-serif !important;
        color: #0F172A !important;
        font-size: 1.1rem !important;
    }

    /* Section divider */
    hr {
        border-color: rgba(147, 197, 253, 0.4) !important;
        margin: 22px 0 !important;
    }

    /* ── Spotlight Dynamic Banners ── */
    .spotlight-banner {
        border-radius: 16px;
        padding: 16px 22px;
        margin-top: 14px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        box-shadow: 0 8px 24px rgba(29, 78, 216, 0.08);
    }
    .spotlight-jobs {
        background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%);
        border: 2px solid #10B981;
    }
    .spotlight-roadmap {
        background: linear-gradient(135deg, #EFF6FF 0%, #F5F3FF 100%);
        border: 2px solid #6366F1;
    }

    /* ── Job Portal Cards ── */
    .portal-card {
        background: #FFFFFF;
        border: 1px solid #CFE2FE;
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 14px;
        box-shadow: 0 4px 14px -2px rgba(29, 78, 216, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 195px;
    }
    .portal-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 24px -4px rgba(29, 78, 216, 0.12);
        border-color: #3B82F6;
    }
    .portal-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        width: 100%;
        padding: 9px 14px;
        border-radius: 9px;
        font-family: 'Outfit', sans-serif;
        font-weight: 800;
        font-size: 0.84rem;
        text-decoration: none !important;
        color: #FFFFFF !important;
        transition: opacity 0.2s ease, transform 0.2s ease;
        margin-top: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.10);
    }
    .portal-btn:hover {
        opacity: 0.92;
        transform: translateY(-1px);
        color: #FFFFFF !important;
    }

    /* ── roadmap.sh Cards ── */
    .roadmap-card {
        background: #FFFFFF;
        border: 1px solid #E0E7FF;
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 4px 16px -2px rgba(99, 102, 241, 0.06);
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    }
    .roadmap-card:hover {
        border-color: #6366F1;
        transform: translateY(-2px);
        box-shadow: 0 10px 26px -4px rgba(99, 102, 241, 0.15);
    }
    .roadmap-badge {
        background: #EEF2FF;
        border: 1px solid #C7D2FE;
        color: #4F46E5;
        padding: 3px 10px;
        border-radius: 9999px;
        font-weight: 800;
        font-size: 0.70rem;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        font-family: 'Outfit', sans-serif;
    }
    .roadmap-btn {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: linear-gradient(135deg, #0052FF 0%, #7C3AED 100%);
        color: #FFFFFF !important;
        padding: 8px 16px;
        border-radius: 9999px;
        font-family: 'Outfit', sans-serif;
        font-weight: 800;
        font-size: 0.82rem;
        text-decoration: none !important;
        box-shadow: 0 3px 12px rgba(124, 58, 237, 0.28);
        transition: all 0.2s ease;
    }
    .roadmap-btn:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(124, 58, 237, 0.4);
        color: #FFFFFF !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── API KEY & ENGINE STATUS ─────────────────────────────────────────────────
server_gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""

# ─── SIDEBAR: CLEAN SETTINGS ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ App Settings")

    if server_gemini_key:
        st.success("🟢 Google Gemini AI is Ready")
    else:
        st.info("ℹ️ Running in Offline Mode (No key needed)")

    provider_choice = st.selectbox(
        "AI Engine",
        options=["Google Gemini AI (Live Online)", "Offline Mode (No Internet Needed)"],
        index=0 if server_gemini_key else 1,
        help="Google Gemini reads your resume and finds matches, missing skills, and writes stronger points."
    )

    provider_key = "gemini" if "Gemini" in provider_choice else "offline"
    api_key = server_gemini_key
    selected_model = os.getenv("GEMINI_MODEL") or "gemini-3.1-flash-lite"

    with st.expander("🔑 Change API Key or Model", expanded=(not bool(server_gemini_key))):
        if provider_key == "gemini":
            api_key = st.text_input(
                "Gemini API Key",
                type="password",
                value=server_gemini_key,
                help="Get your free key from Google AI Studio (aistudio.google.com).",
            )
            selected_model = st.selectbox(
                "Gemini Model",
                ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"],
                index=0,
            )
        else:
            st.caption("Offline mode is on. No API key needed.")

    # Deployment & Testing environment controls
    env_mode = os.getenv("ENVIRONMENT", "development").lower()
    env_samples_flag = os.getenv("SHOW_DEMO_SAMPLES", "true" if env_mode != "production" else "false").lower() in ("true", "1", "yes")
    is_production = env_mode == "production" or not env_samples_flag

    if not is_production:
        with st.expander("🛠️ Testing & Dev Mode", expanded=False):
            show_samples = st.checkbox(
                "Show One-Click Test Samples",
                value=True,
                help="Uncheck to preview the clean production screen without sample buttons. In production deployments, setting SHOW_DEMO_SAMPLES=false hides this permanently."
            )
    else:
        show_samples = False

# ─── SESSION STATE INITIALIZATION ────────────────────────────────────────────
if "resume_area" not in st.session_state:
    st.session_state["resume_area"] = ""
if "jd_area" not in st.session_state:
    st.session_state["jd_area"] = ""

# ─── BRANDED HERO SECTION (LOGO + CLEAN COMPACT TYPOGRAPHY) ──────────────────
if logo_base64:
    st.markdown(
        f"""
        <div class="logo-container">
            <img class="logo-img" src="data:image/png;base64,{logo_base64}" alt="Next Move AI" />
            <div class="brand-badge" style="margin-top: 6px;">⚡ Smart Resume Matcher & Career Launcher</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown('<div style="text-align: center;"><div class="brand-badge">⚡ Next Move AI • Career Intelligence</div></div>', unsafe_allow_html=True)

st.markdown('<div class="hero-title">Turn Your Resume Into An <span class="gradient-text">Interview Winner</span> 🚀</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-subtitle">Match <strong>Your Work Profile</strong> against <strong>The Golden Ticket</strong>. In seconds, our AI calculates your fit score, spots missing skills, and writes upgraded bullet lines so you win the interview.</div>',
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div class="hero-feature-pills">
        <span class="hero-pill">⚡ 4-Layer ATS Scanner</span>
        <span class="hero-pill">🎯 Skill Gap Radar</span>
        <span class="hero-pill">💼 Live Job Openings</span>
        <span class="hero-pill">🗺️ roadmap.sh Level-Up</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── SAMPLE QUICK-LOADERS (TEST GOOD VS LOW SCORE) ───────────────────────────
if show_samples:
    st.markdown("<div style='margin-bottom: 8px; font-weight: 700; color: #1E3A8A; font-family: Outfit, sans-serif; font-size: 0.88rem;'>💡 Instant One-Click Test Samples:</div>", unsafe_allow_html=True)
    demo_col1, demo_col2, demo_col3 = st.columns(3, gap="small")

    with demo_col1:
        if st.button("⭐ High Match (95% • Unlocks Job Offers)", use_container_width=True):
            r_path = APP_DIR / "samples" / "sample_high_score_resume.txt"
            j_path = APP_DIR / "samples" / "sample_high_score_jd.txt"
            if r_path.exists() and j_path.exists():
                st.session_state["resume_area"] = r_path.read_text(encoding="utf-8")
                st.session_state["jd_area"] = j_path.read_text(encoding="utf-8")
                if "latest_report" in st.session_state:
                    del st.session_state["latest_report"]
                st.rerun()

    with demo_col2:
        if st.button("🛠️ Low Match (<70% • Unlocks roadmap.sh)", use_container_width=True):
            r_path = APP_DIR / "samples" / "sample_low_score_resume.txt"
            j_path = APP_DIR / "samples" / "sample_low_score_jd.txt"
            if r_path.exists() and j_path.exists():
                st.session_state["resume_area"] = r_path.read_text(encoding="utf-8")
                st.session_state["jd_area"] = j_path.read_text(encoding="utf-8")
                if "latest_report" in st.session_state:
                    del st.session_state["latest_report"]
                st.rerun()

    with demo_col3:
        if st.button("💻 Frontend Dev Role Sample", use_container_width=True):
            r_path = APP_DIR / "samples" / "sample_resume_frontend.txt"
            j_path = APP_DIR / "samples" / "sample_jd_frontend.txt"
            if r_path.exists() and j_path.exists():
                st.session_state["resume_area"] = r_path.read_text(encoding="utf-8")
                st.session_state["jd_area"] = j_path.read_text(encoding="utf-8")
                if "latest_report" in st.session_state:
                    del st.session_state["latest_report"]
                st.rerun()

    st.markdown("<div style='margin-bottom: 16px;'></div>", unsafe_allow_html=True)

# ─── TWO INPUT COLUMNS (COMPACT HEIGHT & PROPORTIONS) ────────────────────────
box_height = 190 if "latest_report" in st.session_state else 260

col1, col2 = st.columns(2, gap="medium")

with col1:
    st.markdown('<div style="margin-bottom: 8px;"><span class="step-badge step-blue">STEP 1</span><span style="font-size: 1.12rem; font-weight: 800; color: #0F172A; font-family: Outfit, sans-serif;">📄 1. Your Work Profile (Career DNA)</span></div>', unsafe_allow_html=True)
    resume_file = st.file_uploader(
        "Upload your resume file (PDF, Word, or Text)",
        type=["pdf", "docx", "txt"],
        key="resume_uploader",
    )
    if resume_file is not None:
        try:
            extracted_resume = extract_text(resume_file.getvalue(), resume_file.name)
            st.session_state["resume_area"] = extracted_resume
            st.success(f"✓ Read {len(extracted_resume.split())} words from {resume_file.name}")
        except Exception as e:
            st.error(f"Error reading file: {e}")

    resume_text = st.text_area(
        "Your Work Profile (Experience, Skills & Projects):",
        height=box_height,
        placeholder="Paste your resume here — your past work, skills, projects, and what you built...",
        key="resume_area",
    )

with col2:
    st.markdown('<div style="margin-bottom: 8px;"><span class="step-badge step-purple">STEP 2</span><span style="font-size: 1.12rem; font-weight: 800; color: #0F172A; font-family: Outfit, sans-serif;">🎯 2. The Golden Ticket (The Dream Requisition)</span></div>', unsafe_allow_html=True)
    jd_file = st.file_uploader(
        "Upload the job description file (Optional)",
        type=["txt", "pdf", "docx"],
        key="jd_uploader",
    )
    if jd_file is not None:
        try:
            extracted_jd = extract_text(jd_file.getvalue(), jd_file.name)
            st.session_state["jd_area"] = extracted_jd
            st.success(f"✓ Read {len(extracted_jd.split())} words from {jd_file.name}")
        except Exception as e:
            st.error(f"Error reading job description: {e}")

    jd_text = st.text_area(
        "The Golden Ticket (Job Requirements & Duties):",
        height=box_height,
        placeholder="Paste the job requirements here — the tools they want, the duties, and the experience needed...",
        key="jd_area",
    )

# ─── BIG EYE-CATCHING ACTION BUTTON WITH SIGNATURE GRADIENT ──────────────────
st.markdown("<div style='margin-top: 20px; margin-bottom: 16px;'>", unsafe_allow_html=True)
analyze_btn = st.button("🔥 Scan Match & Level Up My Resume", type="primary", use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

if analyze_btn:
    if not resume_text.strip():
        st.warning("⚠️ Please provide Your Work Profile first so we can check it!")
    elif not jd_text.strip():
        st.warning("⚠️ Please provide The Golden Ticket job description so we can compare it!")
    elif provider_key != "offline" and not api_key:
        st.warning("⚠️ Please enter your API key in the sidebar, or switch to Offline Mode.")
    else:
        with st.spinner("🤖 Next Move AI is scanning your profile... finding ways to boost your match score..."):
            try:
                agent = ResumeMatcherAgent(
                    api_key=api_key,
                    provider=provider_key,
                    model_name=selected_model,
                )
                report: ResumeMatchReport = agent.analyze(resume_text, jd_text)
                st.session_state["latest_report"] = report
                st.toast(f"🎉 Match Scan Ready! Score: {report.match_score}%", icon="🎯")
            except Exception as e:
                st.error(f"❌ Scan failed: {e}")

# ─── REUSABLE RECOMMENDATION PANELS (JOB OPENINGS & ROADMAP.SH) ─────────────
def render_job_openings_section(target_role: str, top_skills: list, score: int, is_primary: bool = True):
    if is_primary:
        st.markdown(
            f"""
            <div style="background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%); border: 1.5px solid #10B981; border-radius: 14px; padding: 14px 18px; margin-bottom: 16px; display: flex; align-items: center; justify-content: space-between;">
                <div>
                    <div style="font-size: 0.72rem; font-weight: 800; color: #047857; text-transform: uppercase; letter-spacing: 0.08em; font-family: Outfit, sans-serif;">🎉 High Match Recommendation ({score}%)</div>
                    <div style="font-size: 1.05rem; font-weight: 800; color: #064E3B; font-family: Outfit, sans-serif; margin-top: 2px;">Your Profile Qualifies for Live Roles!</div>
                    <div style="font-size: 0.84rem; color: #065F46; margin-top: 2px;">We filtered top hiring platforms specifically for your verified tech stack and target role: <strong>{target_role}</strong>.</div>
                </div>
                <div style="font-size: 2rem;">💼</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f"### 💼 Live Job Openings: {target_role}")
        st.caption(f"Search matching openings for **{target_role}** across leading hiring platforms.")

    loc_c1, loc_c2 = st.columns([2, 1], gap="small")
    with loc_c1:
        job_location = st.text_input(
            "📍 Filter Location (updates links live):",
            value="Remote",
            key=f"job_loc_filter_{'primary' if is_primary else 'sec'}",
            help="Type Remote, or any city/country (e.g. United States, San Francisco, Bangalore, London)"
        )
    with loc_c2:
        st.markdown(
            f"""
            <div style="padding-top: 24px; font-size: 0.82rem; color: #475569;">
                <strong>Role:</strong> <span style="color: #1D4ED8; font-weight: 700;">{target_role}</span><br/>
                <strong>Skills:</strong> {', '.join(top_skills[:3]) if top_skills else 'Software Engineering'}
            </div>
            """,
            unsafe_allow_html=True,
        )

    portals = get_job_search_portals(target_role, top_skills, location=job_location or "Remote")

    p_col1, p_col2, p_col3 = st.columns(3, gap="medium")
    cols = [p_col1, p_col2, p_col3]

    for idx, p in enumerate(portals):
        col = cols[idx % 3]
        with col:
            st.markdown(
                f"""
                <div class="portal-card" style="border-top: 4px solid {p['accent_color']};">
                    <div>
                        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
                            <span style="font-size: 1.15rem;">{p['icon']} <strong style="color: #0F172A; font-family: Outfit, sans-serif; font-size: 0.95rem;">{p['name']}</strong></span>
                        </div>
                        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                            <span style="display: inline-block; background: #F1F5F9; color: {p['accent_color']}; font-size: 0.68rem; font-weight: 800; padding: 2px 8px; border-radius: 9999px; letter-spacing: 0.04em;">
                                {p['badge']}
                            </span>
                            <span style="font-size: 0.68rem; color: #059669; font-weight: 700;">
                                <span class="pulse-dot"></span>Live Openings
                            </span>
                        </div>
                        <p style="color: #475569; font-size: 0.82rem; line-height: 1.45; margin-bottom: 12px; min-height: 38px;">
                            {p['tagline']}
                        </p>
                    </div>
                    <a href="{p['url']}" target="_blank" class="portal-btn" style="background: {p['accent_color']};">
                        Apply on {p['name'].split()[0]} ↗
                    </a>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_roadmap_section(target_role: str, missing_skills: list, target_areas: list, score: int, is_primary: bool = True):
    if is_primary:
        st.markdown(
            f"""
            <div style="background: linear-gradient(135deg, #EFF6FF 0%, #F5F3FF 100%); border: 1.5px solid #6366F1; border-radius: 14px; padding: 14px 18px; margin-bottom: 16px; display: flex; align-items: center; justify-content: space-between;">
                <div>
                    <div style="font-size: 0.72rem; font-weight: 800; color: #4F46E5; text-transform: uppercase; letter-spacing: 0.08em; font-family: Outfit, sans-serif;">🗺️ Personalized Level-Up Plan ({score}%)</div>
                    <div style="font-size: 1.05rem; font-weight: 800; color: #1E1B4B; font-family: Outfit, sans-serif; margin-top: 2px;">Your Step-by-Step Path on roadmap.sh</div>
                    <div style="font-size: 0.84rem; color: #4338CA; margin-top: 2px;">We mapped your specific skill gaps to official interactive developer roadmaps on <strong>roadmap.sh</strong> to reach a 90%+ match score.</div>
                </div>
                <div style="font-size: 2rem;">🚀</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f"### 🗺️ Continuous Growth: roadmap.sh Guides")
        st.caption(f"Sharpen advanced competencies for **{target_role}** with industry-standard roadmaps.")

    recs = get_roadmap_recommendations(target_role, missing_skills, target_areas)

    for r in recs:
        st.markdown(
            f"""
            <div class="roadmap-card">
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; flex-wrap: wrap; gap: 8px;">
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span style="font-size: 1.4rem;">{r['icon']}</span>
                        <div>
                            <h4 style="margin: 0; color: #0F172A; font-weight: 800; font-size: 0.98rem;">{r['title']}</h4>
                            <span style="font-size: 0.72rem; color: #64748B; font-weight: 600;">{r['tag']}</span>
                        </div>
                    </div>
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span class="roadmap-badge">{r['badge']}</span>
                        <span style="background: #F1F5F9; color: #334155; font-size: 0.72rem; font-weight: 700; padding: 3px 9px; border-radius: 9999px;">⏱️ {r['time_estimate']}</span>
                    </div>
                </div>
                <p style="color: #475569; font-size: 0.86rem; line-height: 1.5; margin: 8px 0 10px 0;">
                    <strong style="color: #1E40AF;">Why Prioritize This:</strong> {r['reason']}
                </p>
                <div style="background: #F8FAFC; border-left: 3px solid #6366F1; border-radius: 8px; padding: 10px 14px; margin-bottom: 12px; font-size: 0.84rem;">
                    <span style="color: #4338CA; font-weight: 800;">🎯 Action Item:</span>
                    <span style="color: #1E293B; font-weight: 600;"> {r['action']}</span>
                </div>
                <div style="display: flex; justify-content: flex-end;">
                    <a href="{r['url']}" target="_blank" class="roadmap-btn">
                        Open Interactive Roadmap on roadmap.sh ↗
                    </a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ─── RESULTS DISPLAY (REFINED FONT SIZES & ELEGANT DASHBOARD) ────────────────
if "latest_report" in st.session_state:
    report: ResumeMatchReport = st.session_state["latest_report"]
    score = report.match_score

    # Visual Notification Alert Banner
    st.markdown(
        f"""
        <div style="background: linear-gradient(135deg, #EFF6FF 0%, #E0E7FF 100%); border: 2px solid #6366F1; border-radius: 16px; padding: 16px 22px; margin: 24px 0 18px 0; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 8px 24px rgba(99, 102, 241, 0.14);">
            <div style="display: flex; align-items: center; gap: 14px;">
                <span style="font-size: 1.6rem;">🎯</span>
                <span style="color: #0F172A; font-weight: 800; font-size: 1.05rem; font-family: Outfit, sans-serif;">
                    Match Scan Ready! Your Interview Fit Score: <span style="color: #059669; font-size: 1.25rem; font-weight: 900; font-family: 'Space Grotesk', sans-serif;">{score}%</span>
                </span>
            </div>
            <a href="#results-section" style="background: linear-gradient(135deg, #0052FF 0%, #7C3AED 100%); color: #FFFFFF; padding: 10px 20px; border-radius: 10px; text-decoration: none; font-weight: 800; font-size: 0.86rem; box-shadow: 0 4px 14px rgba(124, 58, 237, 0.35); font-family: Outfit, sans-serif;">
                👇 See Your Score & Upgrades
            </a>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Smooth auto-scroll directly to results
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
    st.markdown("<hr>", unsafe_allow_html=True)

    # Simple, exciting verdicts
    if score >= 75:
        score_theme = "score-hero-high"
        num_theme = "score-number-high"
        verdict_text = "🔥 Ready to Win! Top Pick for an Interview"
    elif score >= 50:
        score_theme = "score-hero-mid"
        num_theme = "score-number-mid"
        verdict_text = "⚡ Almost There! Fix a Few Missing Things to Stand Out"
    else:
        score_theme = "score-hero-low"
        num_theme = "score-number-low"
        verdict_text = "🛠️ Needs a Power-Up! Follow the Steps Below to Fix It"

    # Hero Score Card (Compact, Attractive)
    st.markdown(
        f"""
        <div class="score-hero-container {score_theme}">
            <div style="color: #64748B; font-size: 0.74rem; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 8px; font-family: Outfit, sans-serif;">
                🏆 YOUR INTERVIEW FIT SCORECARD
            </div>
            <div class="score-number {num_theme}">{score}%</div>
            <div class="score-verdict">{verdict_text}</div>
            <p style="color: #475569; max-width: 740px; font-size: 0.94rem; margin-top: 8px; line-height: 1.6; font-weight: 500;">
                {report.summary}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 4-Metric Grid with Clean Spacing & Visual Progress Bars
    tech_score = report.score_breakdown.technical_skills
    exp_score = report.score_breakdown.experience_alignment
    edu_score = report.score_breakdown.education_and_certifications
    soft_score = report.score_breakdown.soft_skills

    m1, m2, m3, m4 = st.columns(4, gap="small")
    with m1:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-label">🛠️ Tech Skills & Tools</div>
                <div class="metric-value" style="color: #1D4ED8;">{tech_score}%</div>
                <div class="metric-progress-bg">
                    <div class="metric-progress-fill" style="width: {tech_score}%; background: linear-gradient(90deg, #3B82F6 0%, #1D4ED8 100%);"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-label">💼 Real Job Experience</div>
                <div class="metric-value" style="color: #6D28D9;">{exp_score}%</div>
                <div class="metric-progress-bg">
                    <div class="metric-progress-fill" style="width: {exp_score}%; background: linear-gradient(90deg, #8B5CF6 0%, #6D28D9 100%);"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-label">🎓 Degrees & Certs</div>
                <div class="metric-value" style="color: #059669;">{edu_score}%</div>
                <div class="metric-progress-bg">
                    <div class="metric-progress-fill" style="width: {edu_score}%; background: linear-gradient(90deg, #10B981 0%, #059669 100%);"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f"""
            <div class="metric-box">
                <div class="metric-label">🤝 People & Teamwork</div>
                <div class="metric-value" style="color: #D97706;">{soft_score}%</div>
                <div class="metric-progress-bg">
                    <div class="metric-progress-fill" style="width: {soft_score}%; background: linear-gradient(90deg, #F59E0B 0%, #D97706 100%);"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    target_role = getattr(report, "target_role", "")
    if not target_role or target_role == "Software Engineer":
        target_role = detect_role_from_text(jd_text, fallback="Software Engineer")

    top_skills = [k for k in report.present_keywords if len(k) > 2]
    if not top_skills:
        top_skills = ["Software", "Development"]

    missing_skills = [k for k in report.missing_keywords]
    roadmap_recs = get_roadmap_recommendations(target_role, missing_skills, report.target_areas)

    # ── High-Impact Dynamic Spotlight Banner ──
    if score >= 70:
        st.markdown(
            f"""
            <div class="spotlight-banner spotlight-jobs">
                <div style="display: flex; align-items: center; gap: 14px;">
                    <span style="font-size: 2rem;">🎉</span>
                    <div>
                        <div style="color: #065F46; font-size: 0.74rem; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; font-family: Outfit, sans-serif;">
                            STRONG MATCH QUALIFIED ({score}%)
                        </div>
                        <div style="color: #064E3B; font-size: 1.05rem; font-weight: 800; font-family: Outfit, sans-serif;">
                            Live Job Openings Tailored to Your Profile Are Ready!
                        </div>
                        <div style="color: #047857; font-size: 0.84rem; margin-top: 2px;">
                            We pre-filtered matching <strong>{target_role}</strong> openings across LinkedIn, Google Jobs, Indeed, Wellfound, Glassdoor & RemoteOK.
                        </div>
                    </div>
                </div>
                <a href="#tab-jobs-anchor" style="background: linear-gradient(135deg, #059669 0%, #10B981 100%); color: #FFFFFF; padding: 10px 18px; border-radius: 10px; text-decoration: none; font-weight: 800; font-size: 0.84rem; font-family: Outfit, sans-serif; white-space: nowrap; box-shadow: 0 4px 14px rgba(16, 185, 129, 0.32);">
                    💼 View Matching Jobs
                </a>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="spotlight-banner spotlight-roadmap">
                <div style="display: flex; align-items: center; gap: 14px;">
                    <span style="font-size: 2rem;">🗺️</span>
                    <div>
                        <div style="color: #4338CA; font-size: 0.74rem; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; font-family: Outfit, sans-serif;">
                            TARGETED LEVEL-UP PLAN ({score}%)
                        </div>
                        <div style="color: #1E1B4B; font-size: 1.05rem; font-weight: 800; font-family: Outfit, sans-serif;">
                            Personalized roadmap.sh Guides To Bridge Your Missing Skills
                        </div>
                        <div style="color: #4F46E5; font-size: 0.84rem; margin-top: 2px;">
                            Close the {len(report.target_areas)} identified skill gaps to boost your interview readiness from {score}% to 90%+.
                        </div>
                    </div>
                </div>
                <a href="#tab-roadmap-anchor" style="background: linear-gradient(135deg, #0052FF 0%, #7C3AED 100%); color: #FFFFFF; padding: 10px 18px; border-radius: 10px; text-decoration: none; font-weight: 800; font-size: 0.84rem; font-family: Outfit, sans-serif; white-space: nowrap; box-shadow: 0 4px 14px rgba(124, 58, 237, 0.32);">
                    🗺️ View Learning Roadmap
                </a>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Interactive Tab Panels with Dynamic Prioritization ──
    if score >= 70:
        (
            tab_jobs,
            tab_targets,
            tab_positives,
            tab_keywords,
            tab_bullets,
            tab_interview,
            tab_roadmap,
            tab_export,
        ) = st.tabs([
            "💼 Live Job Openings (Matched to You)",
            "🎯 Skill Gaps (Fix These First)",
            "⭐ Your Superpowers (Where You Shine)",
            "🏷️ Magic Words (Company Scanner Check)",
            "✍️ Upgraded Resume Lines (Before & After)",
            "🎙️ Smart Interview Answers (Win The Room)",
            "🗺️ roadmap.sh Skills Boost",
            "📥 Get Your Game Plan (Download)",
        ])

        with tab_jobs:
            st.markdown('<div id="tab-jobs-anchor"></div>', unsafe_allow_html=True)
            render_job_openings_section(target_role, top_skills, score, is_primary=True)

        with tab_roadmap:
            render_roadmap_section(target_role, missing_skills, report.target_areas, score, is_primary=False)

    else:
        (
            tab_roadmap,
            tab_targets,
            tab_positives,
            tab_keywords,
            tab_bullets,
            tab_interview,
            tab_jobs,
            tab_export,
        ) = st.tabs([
            "🗺️ roadmap.sh Career Roadmaps (Level Up Here!)",
            "🎯 Skill Gaps (Fix These First)",
            "⭐ Your Superpowers (Where You Shine)",
            "🏷️ Magic Words (Company Scanner Check)",
            "✍️ Upgraded Resume Lines (Before & After)",
            "🎙️ Smart Interview Answers (Win The Room)",
            "💼 Explore Job Openings",
            "📥 Get Your Game Plan (Download)",
        ])

        with tab_roadmap:
            st.markdown('<div id="tab-roadmap-anchor"></div>', unsafe_allow_html=True)
            render_roadmap_section(target_role, missing_skills, report.target_areas, score, is_primary=True)

        with tab_jobs:
            render_job_openings_section(target_role, top_skills, score, is_primary=False)

    # Tab 1: Skill Gaps
    with tab_targets:
        st.markdown("### 🎯 Missing Skills to Add to Your Resume")
        st.caption("Here are the top things the company is asking for that are missing from your resume. Adding these will instantly boost your score.")
        for gap in report.target_areas:
            badge_class = f"badge-{gap.severity.lower()}"
            badge_label = "MUST-HAVE" if gap.severity.lower() == "high" else ("GOOD TO HAVE" if gap.severity.lower() == "medium" else "BONUS")
            st.markdown(
                f"""
                <div class="glass-card" style="border-left: 4px solid #2563EB;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                        <h4 style="margin: 0; color: #0F172A; font-weight: 800; font-size: 1rem;">{gap.area}</h4>
                        <span class="{badge_class}">{badge_label}</span>
                    </div>
                    <p style="color: #475569; margin-bottom: 10px; font-size: 0.88rem; line-height: 1.55;">
                        <strong style="color: #1E40AF;">Why The Boss Cares:</strong> {gap.reason}
                    </p>
                    <div style="background: #F0F6FE; border-radius: 10px; padding: 10px 14px; border: 1px solid #BFDBFE; font-size: 0.88rem;">
                        <span style="color: #1D4ED8; font-weight: 800;">💡 How You Can Add This:</span>
                        <span style="color: #1E293B; font-weight: 600;"> {gap.recommendation}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Tab 2: Strengths / Superpowers
    with tab_positives:
        st.markdown("### ⭐ Where Your Resume Shines Bright")
        st.caption("These are your top strengths that directly match what the company is searching for.")
        for pos in report.positives:
            st.markdown(
                f"""
                <div class="glass-card" style="border-left: 4px solid #10B981; padding: 14px 18px;">
                    <div style="display: flex; align-items: center; gap: 12px;">
                        <span style="color: #059669; font-size: 1.25rem; font-weight: 900;">★</span>
                        <span style="color: #0F172A; font-weight: 700; font-size: 0.92rem; line-height: 1.5;">{pos}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Tab 3: Magic Keywords
    with tab_keywords:
        st.markdown("### 🏷️ Magic Words Companies Scan For")
        st.caption("Companies use scanning software (ATS) to filter resumes. Putting these exact words into your resume helps you pass the automatic filter.")

        k_col1, k_col2 = st.columns(2, gap="medium")
        with k_col1:
            st.markdown("#### ❌ Missing Magic Words (Add These to Pass the Filter)")
            if report.missing_keywords:
                pills_html = "".join([f'<span class="pill-missing">{k}</span>' for k in report.missing_keywords])
                st.markdown(f"<div style='margin-top: 8px;'>{pills_html}</div>", unsafe_allow_html=True)
            else:
                st.success("🎉 Great! You already have all the important magic keywords in your resume.")

        with k_col2:
            st.markdown("#### ✅ Unlocked Magic Words (Already in Your Resume)")
            if report.present_keywords:
                pills_present_html = "".join([f'<span class="pill-present">{k}</span>' for k in report.present_keywords])
                st.markdown(f"<div style='margin-top: 8px;'>{pills_present_html}</div>", unsafe_allow_html=True)
            else:
                st.info("No matching magic keywords found yet.")

    # Tab 4: Upgraded Resume Lines
    with tab_bullets:
        st.markdown("### ✍️ High-Power Resume Line Upgrades")
        st.caption("Turn plain, ordinary resume sentences into strong achievement lines that show numbers and real results.")

        for idx, bullet in enumerate(report.bullet_suggestions, 1):
            st.markdown(
                f"""
                <div class="rewrite-card">
                    <div style="font-weight: 800; color: #7C3AED; font-size: 0.74rem; margin-bottom: 8px; letter-spacing: 0.08em; font-family: Outfit, sans-serif;">UPGRADE #{idx}</div>
                    <div style="margin-bottom: 10px; font-size: 0.88rem;">
                        <span style="color: #DC2626; font-weight: 800;">❌ Plain / Boring Line:</span>
                        <span style="color: #64748B; text-decoration: line-through;"> {bullet.original}</span>
                    </div>
                    <div style="background: #F0FDF4; border-left: 3.5px solid #16A34A; padding: 10px 14px; border-radius: 8px; margin-bottom: 10px; font-size: 0.90rem;">
                        <span style="color: #15803D; font-weight: 800;">⚡ Upgraded Power Line:</span>
                        <span style="color: #0F172A; font-weight: 700;"> {bullet.suggested}</span>
                    </div>
                    <div style="font-size: 0.82rem; color: #475569; line-height: 1.5;">
                        <strong style="color: #1E40AF;">Why This Wins:</strong> {bullet.reason}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Tab 5: Smart Interview Answers
    with tab_interview:
        st.markdown("### 🎙️ Ready-Made Answers for Tough Interview Questions")
        st.caption("If an interviewer asks you about a tool or skill you don't have yet, use these smart answers to flip the question into a win.")
        for idx, point in enumerate(report.interview_talking_points, 1):
            st.markdown(
                f"""
                <div class="glass-card" style="border-left: 4px solid #7C3AED; padding: 16px 20px;">
                    <div style="font-weight: 800; color: #7C3AED; margin-bottom: 6px; font-size: 0.78rem; letter-spacing: 0.06em; font-family: Outfit, sans-serif;">WINNING ANSWER #{idx}</div>
                    <div style="color: #0F172A; font-size: 0.96rem; line-height: 1.6; font-weight: 600;">"{point}"</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Tab 6: Download Your Game Plan
    with tab_export:
        st.markdown("### 📥 Save Your Complete Job Game Plan")
        st.caption("Download your full report so you can read it anytime or make changes to your resume offline.")

        bullets_md = "\n".join([f"- **Plain:** {b.original}\n  **Upgraded:** {b.suggested}\n  **Why:** {b.reason}" for b in report.bullet_suggestions])
        positives_md = "\n".join(['- ' + p for p in report.positives])
        targets_md = "\n".join([f"- **[{g.severity}] {g.area}**: {g.recommendation} (*Why:* {g.reason})" for g in report.target_areas])
        missing_kw = ', '.join(report.missing_keywords)
        roadmap_md = "\n".join([f"- **{r['title']}** ({r['url']}): {r['reason']} (Time: {r['time_estimate']})" for r in roadmap_recs])

        report_md = f"""# ⚡ Next Move AI • Job Match Game Plan
**Target Role:** {target_role}
**Interview Fit Score:** {report.match_score}/100

## 🏆 Summary
{report.summary}

## 📊 Score Breakdown
- Tech Skills & Tools: {report.score_breakdown.technical_skills}/100
- Real Job Experience: {report.score_breakdown.experience_alignment}/100
- Degrees & Certificates: {report.score_breakdown.education_and_certifications}/100
- People & Teamwork: {report.score_breakdown.soft_skills}/100

## ⭐ Your Superpowers (Where You Shine)
{positives_md}

## 🎯 Skill Gaps (Fix These First)
{targets_md}

## 🏷️ Missing Magic Words
{missing_kw}

## ✍️ Upgraded Resume Lines
{bullets_md}

## 🗺️ Recommended roadmap.sh Guides
{roadmap_md}
"""
        json_str = json.dumps(report.model_dump(), indent=2)

        exp_c1, exp_c2 = st.columns(2, gap="medium")
        with exp_c1:
            st.download_button(
                "📄 Download Game Plan (.md file)",
                data=report_md,
                file_name="nextmove_job_game_plan.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with exp_c2:
            st.download_button(
                "📊 Download Raw Data (.json file)",
                data=json_str,
                file_name="nextmove_raw_data.json",
                mime="application/json",
                use_container_width=True,
            )
