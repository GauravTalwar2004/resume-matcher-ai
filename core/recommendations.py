import urllib.parse
import re
from typing import List, Dict, Any, Optional

# Curated mapping of roles and skills to official roadmap.sh guides
ROADMAP_SH_SLUGS: Dict[str, Dict[str, str]] = {
    "product manager": {"title": "Product Manager Roadmap", "url": "https://roadmap.sh/product-manager", "icon": "🧭", "tag": "Product Strategy & Execution"},
    "product management": {"title": "Product Manager Roadmap", "url": "https://roadmap.sh/product-manager", "icon": "🧭", "tag": "Product Strategy & Execution"},
    "ux design": {"title": "UX Design Roadmap", "url": "https://roadmap.sh/ux-design", "icon": "🎨", "tag": "User Experience & Research"},
    "ui design": {"title": "UX Design Roadmap", "url": "https://roadmap.sh/ux-design", "icon": "🎨", "tag": "User Experience & Design"},
    "data analyst": {"title": "Data Analyst Roadmap", "url": "https://roadmap.sh/data-analyst", "icon": "📊", "tag": "Analytics & Insights"},
    "bi analyst": {"title": "BI Analyst Roadmap", "url": "https://roadmap.sh/bi-analyst", "icon": "📈", "tag": "Business Intelligence"},
    "engineering manager": {"title": "Engineering Manager Roadmap", "url": "https://roadmap.sh/engineering-manager", "icon": "👥", "tag": "Leadership & Strategy"},
    "technical writer": {"title": "Technical Writer Roadmap", "url": "https://roadmap.sh/technical-writer", "icon": "✍️", "tag": "Documentation & Comms"},
    "backend": {"title": "Backend Developer Roadmap", "url": "https://roadmap.sh/backend", "icon": "⚙️", "tag": "Core Role Path"},
    "frontend": {"title": "Frontend Developer Roadmap", "url": "https://roadmap.sh/frontend", "icon": "🎨", "tag": "Core Role Path"},
    "full stack": {"title": "Full Stack Developer Roadmap", "url": "https://roadmap.sh/full-stack", "icon": "🚀", "tag": "Core Role Path"},
    "fullstack": {"title": "Full Stack Developer Roadmap", "url": "https://roadmap.sh/full-stack", "icon": "🚀", "tag": "Core Role Path"},
    "devops": {"title": "DevOps & Cloud Engineer Roadmap", "url": "https://roadmap.sh/devops", "icon": "♾️", "tag": "Infrastructure"},
    "cloud": {"title": "DevOps & Cloud Engineer Roadmap", "url": "https://roadmap.sh/devops", "icon": "☁️", "tag": "Cloud Architecture"},
    "docker": {"title": "Docker Containerization Roadmap", "url": "https://roadmap.sh/docker", "icon": "🐳", "tag": "Containers & Packaging"},
    "kubernetes": {"title": "Kubernetes Orchestration Roadmap", "url": "https://roadmap.sh/kubernetes", "icon": "☸️", "tag": "Cloud Native"},
    "aws": {"title": "AWS Cloud Practitioner & Architect", "url": "https://roadmap.sh/aws", "icon": "☁️", "tag": "Cloud Platform"},
    "python": {"title": "Python Developer Roadmap", "url": "https://roadmap.sh/python", "icon": "🐍", "tag": "Programming Language"},
    "javascript": {"title": "JavaScript Language Mastery", "url": "https://roadmap.sh/javascript", "icon": "📜", "tag": "Web Development"},
    "typescript": {"title": "TypeScript Mastery Roadmap", "url": "https://roadmap.sh/typescript", "icon": "📘", "tag": "Modern Frontend/Backend"},
    "react": {"title": "React.js Ecosystem Roadmap", "url": "https://roadmap.sh/react", "icon": "⚛️", "tag": "Frontend Framework"},
    "nodejs": {"title": "Node.js Backend Developer Roadmap", "url": "https://roadmap.sh/nodejs", "icon": "🟢", "tag": "Backend Runtime"},
    "node": {"title": "Node.js Backend Developer Roadmap", "url": "https://roadmap.sh/nodejs", "icon": "🟢", "tag": "Backend Runtime"},
    "postgresql": {"title": "PostgreSQL & Database Design", "url": "https://roadmap.sh/postgresql-dba", "icon": "🐘", "tag": "Relational Databases"},
    "sql": {"title": "SQL Mastery Roadmap", "url": "https://roadmap.sh/sql", "icon": "🗄️", "tag": "Data & Querying"},
    "system design": {"title": "System Design & Architecture", "url": "https://roadmap.sh/system-design", "icon": "🏛️", "tag": "High-Scalability Systems"},
    "architecture": {"title": "Software Design & Architecture", "url": "https://roadmap.sh/software-design-architecture", "icon": "📐", "tag": "Engineering Leadership"},
    "ai": {"title": "AI & Data Scientist Roadmap", "url": "https://roadmap.sh/ai-data-scientist", "icon": "🧠", "tag": "Artificial Intelligence"},
    "data science": {"title": "AI & Data Scientist Roadmap", "url": "https://roadmap.sh/ai-data-scientist", "icon": "📊", "tag": "Data & Modeling"},
    "machine learning": {"title": "Machine Learning & MLOps Roadmap", "url": "https://roadmap.sh/mlops", "icon": "🤖", "tag": "Machine Learning"},
    "mlops": {"title": "MLOps Roadmap", "url": "https://roadmap.sh/mlops", "icon": "🤖", "tag": "Production AI"},
    "linux": {"title": "Linux Operating System Mastery", "url": "https://roadmap.sh/linux", "icon": "🐧", "tag": "Operating Systems"},
    "git": {"title": "Git & GitHub Version Control", "url": "https://roadmap.sh/git-github", "icon": "🔀", "tag": "Collaboration & CI/CD"},
    "redis": {"title": "Redis In-Memory Database & Caching", "url": "https://roadmap.sh/redis", "icon": "⚡", "tag": "Caching & Queues"},
    "graphql": {"title": "GraphQL API Architecture Roadmap", "url": "https://roadmap.sh/graphql", "icon": "🕸️", "tag": "API Architecture"},
    "qa": {"title": "QA & Software Testing Engineer", "url": "https://roadmap.sh/qa", "icon": "🧪", "tag": "Test Automation"},
    "testing": {"title": "QA & Software Testing Engineer", "url": "https://roadmap.sh/qa", "icon": "🧪", "tag": "Test Automation"},
    "cyber security": {"title": "Cyber Security Roadmap", "url": "https://roadmap.sh/cyber-security", "icon": "🛡️", "tag": "Security & Auth"},
    "security": {"title": "Cyber Security Roadmap", "url": "https://roadmap.sh/cyber-security", "icon": "🛡️", "tag": "Security & Auth"},
    "computer science": {"title": "Computer Science Core Fundamentals", "url": "https://roadmap.sh/computer-science", "icon": "💻", "tag": "Data Structures & Algos"},
    "golang": {"title": "Go Developer Roadmap", "url": "https://roadmap.sh/golang", "icon": "🐹", "tag": "Cloud Native Language"},
    "go": {"title": "Go Developer Roadmap", "url": "https://roadmap.sh/golang", "icon": "🐹", "tag": "Cloud Native Language"},
    "java": {"title": "Java Developer Roadmap", "url": "https://roadmap.sh/java", "icon": "☕", "tag": "Enterprise Architecture"},
}


def _sanitize_search_term(text: str) -> str:
    """Removes special characters, slashes, and excess punctuation that corrupt portal URL query routers."""
    if not text:
        return ""
    cleaned = re.sub(r'[/\\|&+*#()\[\]{}:;?]', ' ', str(text))
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned


def detect_role_from_text(jd_text: str, fallback: str = "Target Role") -> str:
    """
    Intelligently detects or extracts the primary job title from the job description
    across Product, Business, Design, Data, Marketing, Operations, and Engineering roles.
    """
    if not jd_text or not jd_text.strip():
        return fallback

    # 1. Check explicit labeled title lines (e.g., "Job Title: Senior Product Manager")
    explicit_match = re.search(
        r"(?:job\s*title|role|position|designation)\s*[:\-–]\s*([^\n\r|]{3,60})",
        jd_text[:1200],
        flags=re.IGNORECASE,
    )
    if explicit_match:
        candidate_title = explicit_match.group(1).strip(" -–—•*")
        if 3 <= len(candidate_title) <= 60:
            return candidate_title

    # 2. Pattern matching across ALL major career functions (checked on header first, then full JD)
    role_patterns = [
        # Product Management
        ("Senior Product Manager", ["senior product manager", "sr. product manager", "sr product manager", "lead product manager", "principal product manager", "group product manager"]),
        ("Technical Product Manager", ["technical product manager", "tpm"]),
        ("Associate Product Manager", ["associate product manager", "junior product manager", "apm"]),
        ("Product Manager", ["product manager", "product management", "product owner", "head of product", "vp of product"]),
        # Project & Program Management
        ("Technical Program Manager", ["technical program manager"]),
        ("Program Manager", ["program manager"]),
        ("Project Manager", ["project manager", "scrum master", "delivery manager"]),
        # Business & Data Analytics
        ("Business Analyst", ["business analyst", "business systems analyst"]),
        ("Data Analyst", ["data analyst", "analytics engineer", "bi analyst", "business intelligence"]),
        ("Data Scientist & AI Engineer", ["data scientist", "machine learning engineer", "ai engineer", "ml engineer"]),
        ("Data Engineer", ["data engineer", "etl developer"]),
        # Design
        ("Product Designer", ["product designer", "ui/ux designer", "ux/ui designer", "ux designer", "ui designer"]),
        # Marketing, Growth & Sales
        ("Product Marketing Manager", ["product marketing manager", "product marketing"]),
        ("Growth Manager", ["growth manager", "growth marketing", "digital marketing manager"]),
        ("Marketing Manager", ["marketing manager", "brand manager", "content strategist"]),
        ("Account Executive", ["account executive", "sales manager", "business development manager", "sales executive"]),
        # Operations, Finance & HR
        ("Operations Manager", ["operations manager", "supply chain manager", "chief of staff", "strategy & operations"]),
        ("Financial Analyst", ["financial analyst", "finance manager", "chartered accountant"]),
        ("HR Manager", ["hr manager", "human resources", "talent acquisition", "recruiter", "people operations"]),
        # Engineering
        ("Engineering Manager", ["engineering manager", "vp of engineering", "head of engineering"]),
        ("Senior Backend Engineer", ["senior backend", "lead backend", "staff backend", "sr. backend"]),
        ("Backend Engineer", ["backend engineer", "backend developer", "back-end developer", "backend software"]),
        ("Frontend Developer", ["frontend engineer", "frontend developer", "front-end developer", "react developer", "ui engineer"]),
        ("Full Stack Developer", ["full stack", "fullstack", "full-stack"]),
        ("DevOps & Cloud Engineer", ["devops engineer", "cloud engineer", "site reliability", "sre", "platform engineer"]),
        ("Cloud Solutions Architect", ["solutions architect", "cloud architect", "software architect"]),
        ("Mobile App Developer", ["ios developer", "android developer", "flutter developer", "react native"]),
        ("QA & Test Automation Engineer", ["qa engineer", "quality assurance", "test automation", "sdet"]),
        ("Software Engineer", ["software engineer", "software developer", "sde", "swe"]),
    ]

    header_lower = jd_text.lower()[:1200]
    full_lower = jd_text.lower()

    for title, patterns in role_patterns:
        if any(re.search(r"(?<![a-z])" + re.escape(p) + r"(?![a-z])", header_lower) for p in patterns):
            return title

    for title, patterns in role_patterns:
        if any(re.search(r"(?<![a-z])" + re.escape(p) + r"(?![a-z])", full_lower) for p in patterns):
            return title

    return fallback


def get_job_search_portals(role: str, top_skills: List[str], location: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Generates precision search links across top job portals matching the candidate's target role and skills.
    When location is omitted, platforms automatically utilize local/regional matching and remote openings.
    """
    clean_role = _sanitize_search_term(role) or "Product Manager"

    # Pick top 2 most impactful skills for search accuracy (skip redundant words already in role title)
    role_lower_clean = clean_role.lower()
    role_words = set(role_lower_clean.split())
    clean_skills = []
    for s in top_skills:
        sanitized = _sanitize_search_term(s)
        s_low = sanitized.lower()
        if (
            sanitized
            and len(sanitized) > 1
            and s_low not in role_words
            and s_low not in role_lower_clean
            and role_lower_clean not in s_low
        ):
            clean_skills.append(sanitized)
        if len(clean_skills) >= 2:
            break
    skills_query = " ".join(clean_skills)

    # Base search strings (clean, alphanumeric words only)
    full_query = f"{clean_role} {skills_query}".strip()
    encoded_full = urllib.parse.quote_plus(full_query)
    encoded_role = urllib.parse.quote_plus(clean_role)

    clean_loc = _sanitize_search_term(location) if location else ""
    loc_param_linkedin = f"&location={urllib.parse.quote_plus(clean_loc)}" if clean_loc else ""
    loc_param_google = f"+{urllib.parse.quote_plus(clean_loc)}" if clean_loc else ""
    loc_param_indeed = f"&l={urllib.parse.quote_plus(clean_loc)}" if clean_loc else ""
    loc_param_glassdoor = f"&locKeyword={urllib.parse.quote_plus(clean_loc)}" if clean_loc else ""

    # Wellfound role path mapping across all functions (never default non-tech roles to software-engineer)
    wf_slug = None
    role_lower = clean_role.lower()
    if "product manager" in role_lower or "product owner" in role_lower or "product management" in role_lower:
        wf_slug = "product-manager"
    elif "product designer" in role_lower or "ux" in role_lower or "ui" in role_lower or "designer" in role_lower:
        wf_slug = "designer"
    elif "marketing" in role_lower or "growth" in role_lower or "seo" in role_lower or "brand" in role_lower:
        wf_slug = "marketing"
    elif "sales" in role_lower or "account executive" in role_lower or "business development" in role_lower or "customer success" in role_lower:
        wf_slug = "sales"
    elif "operations" in role_lower or "supply chain" in role_lower or "logistics" in role_lower:
        wf_slug = "operations"
    elif "finance" in role_lower or "financial" in role_lower or "accountant" in role_lower:
        wf_slug = "finance"
    elif "hr" in role_lower or "human resource" in role_lower or "recruiter" in role_lower or "people" in role_lower or "talent" in role_lower:
        wf_slug = "recruiter"
    elif "business analyst" in role_lower or "data analyst" in role_lower or "bi analyst" in role_lower:
        wf_slug = "data-analyst"
    elif "project manager" in role_lower or "program manager" in role_lower or "scrum master" in role_lower:
        wf_slug = "project-manager"
    elif "backend" in role_lower:
        wf_slug = "backend-developer"
    elif "frontend" in role_lower:
        wf_slug = "frontend-developer"
    elif "full stack" in role_lower or "fullstack" in role_lower:
        wf_slug = "full-stack-developer"
    elif "devops" in role_lower or "cloud" in role_lower or "sre" in role_lower:
        wf_slug = "devops-engineer"
    elif "data scientist" in role_lower or "machine learning" in role_lower or "ai engineer" in role_lower:
        wf_slug = "data-scientist"
    elif "mobile" in role_lower or "ios" in role_lower or "android" in role_lower:
        wf_slug = "mobile-developer"
    elif "qa" in role_lower or "test" in role_lower:
        wf_slug = "qa-engineer"
    elif "software" in role_lower or "developer" in role_lower or "engineer" in role_lower:
        wf_slug = "software-engineer"

    wf_url = f"https://wellfound.com/role/{wf_slug}" if wf_slug else "https://wellfound.com/jobs"

    portals = [
        {
            "name": "LinkedIn Jobs",
            "icon": "💼",
            "badge": "Top Pick • Direct Recruiters",
            "tagline": "Search 1-click Easy Apply openings matching your exact profile.",
            "url": f"https://www.linkedin.com/jobs/search/?keywords={encoded_full}{loc_param_linkedin}&sortBy=DD",
            "accent_color": "#0A66C2",
        },
        {
            "name": "Google Jobs Search",
            "icon": "🔍",
            "badge": "Aggregated Openings",
            "tagline": "Aggregates hiring portals, company career sites, and job boards live.",
            "url": f"https://www.google.com/search?q={encoded_full}+jobs{loc_param_google}&ibp=htl;jobs",
            "accent_color": "#4285F4",
        },
        {
            "name": "Indeed",
            "icon": "🏢",
            "badge": "High Volume Listings",
            "tagline": "Direct hiring posts with salary insights and instant apply.",
            "url": f"https://www.indeed.com/jobs?q={encoded_full}{loc_param_indeed}&sort=date",
            "accent_color": "#2164F3",
        },
        {
            "name": "Wellfound (AngelList)",
            "icon": "🚀",
            "badge": "Venture-Backed Startups",
            "tagline": "Direct contact with founders and hiring leaders at startups.",
            "url": wf_url,
            "accent_color": "#7C3AED",
        },
        {
            "name": "Glassdoor",
            "icon": "📊",
            "badge": "Verified Salaries & Reviews",
            "tagline": "Compare compensation packages and company culture while applying.",
            "url": f"https://www.glassdoor.com/Job/jobs.htm?sc.keyword={encoded_full}{loc_param_glassdoor}",
            "accent_color": "#0CAA41",
        },
        {
            "name": "RemoteOK",
            "icon": "🌐",
            "badge": "100% Worldwide Remote",
            "tagline": "Top verified global remote opportunities matching your role.",
            "url": f"https://remoteok.com/?search={encoded_role}",
            "accent_color": "#FF4742",
        },
    ]

    return portals


def get_roadmap_recommendations(role: str, missing_skills: List[str], target_areas: List[Any]) -> List[Dict[str, Any]]:
    """
    Curates custom roadmap.sh learning guides matching the target role and missing skill gaps.
    """
    recommendations: List[Dict[str, Any]] = []
    seen_urls = set()

    # 1. Role-based primary roadmap (covers Product, Design, Data, Management & Engineering)
    role_lower = (role or "").lower()
    primary_slug = None
    if "product manager" in role_lower or "product owner" in role_lower or "product management" in role_lower:
        primary_slug = "product manager"
    elif "design" in role_lower or "ux" in role_lower or "ui" in role_lower:
        primary_slug = "ux design"
    elif "data analyst" in role_lower or "business analyst" in role_lower or "bi analyst" in role_lower:
        primary_slug = "data analyst"
    elif "engineering manager" in role_lower or "project manager" in role_lower or "program manager" in role_lower:
        primary_slug = "engineering manager"
    elif "backend" in role_lower:
        primary_slug = "backend"
    elif "frontend" in role_lower or "react" in role_lower:
        primary_slug = "frontend"
    elif "full stack" in role_lower or "fullstack" in role_lower:
        primary_slug = "full stack"
    elif "devops" in role_lower or "cloud" in role_lower or "sre" in role_lower:
        primary_slug = "devops"
    elif "data" in role_lower or "ai" in role_lower or "ml" in role_lower:
        primary_slug = "ai"
    elif "architect" in role_lower or "system design" in role_lower:
        primary_slug = "system design"
    elif "qa" in role_lower or "test" in role_lower:
        primary_slug = "qa"
    elif "writer" in role_lower or "content" in role_lower or "documentation" in role_lower:
        primary_slug = "technical writer"
    elif "software" in role_lower or "developer" in role_lower or "engineer" in role_lower:
        primary_slug = "backend"
    elif "manager" in role_lower or "product" in role_lower or "strategy" in role_lower:
        primary_slug = "product manager"
    elif "analyst" in role_lower or "finance" in role_lower or "operations" in role_lower or "marketing" in role_lower or "growth" in role_lower:
        primary_slug = "data analyst"
    else:
        primary_slug = None

    if primary_slug and primary_slug in ROADMAP_SH_SLUGS:
        item = ROADMAP_SH_SLUGS[primary_slug]
        recommendations.append({
            "title": item["title"],
            "url": item["url"],
            "icon": item["icon"],
            "badge": "Recommended Foundation",
            "tag": item["tag"],
            "reason": f"Master the complete industry-standard milestones for a high-performing {role}.",
            "action": "Follow the step-by-step interactive tree to complete core prerequisites.",
            "time_estimate": "3 - 5 weeks",
        })
        seen_urls.add(item["url"])
    else:
        recommendations.append({
            "title": f"{role} Career & Skill Roadmaps",
            "url": "https://roadmap.sh/roadmaps",
            "icon": "🧭",
            "badge": "Role-Agnostic Explorer",
            "tag": "Career Tracks & Skills",
            "reason": f"Explore interactive skill tracks and adjacent frameworks tailored to strengthen your {role} profile.",
            "action": "Pick the highest-priority gap from your Skill Gaps tab and build 1 measurable portfolio case study.",
            "time_estimate": "2 - 4 weeks",
        })
        seen_urls.add("https://roadmap.sh/roadmaps")

    # 2. Check missing skills and target areas against roadmap.sh slugs
    combined_missing = []
    for s in missing_skills:
        combined_missing.append(s.lower())
    for gap in target_areas:
        area_str = getattr(gap, 'area', str(gap)).lower()
        combined_missing.append(area_str)

    for text in combined_missing:
        for slug, data in ROADMAP_SH_SLUGS.items():
            if re.search(r"(?<![a-z])" + re.escape(slug) + r"(?![a-z])", text) and data["url"] not in seen_urls:
                recommendations.append({
                    "title": data["title"],
                    "url": data["url"],
                    "icon": data["icon"],
                    "badge": f"Fix Gap: {slug.title()}",
                    "tag": data["tag"],
                    "reason": "This skill was identified as a critical gap for your target role. roadmap.sh provides an interactive path to master it.",
                    "action": f"Complete the hands-on checkpoints and build 1 concrete portfolio case study for {slug.title()}.",
                    "time_estimate": "1 - 2 weeks",
                })
                seen_urls.add(data["url"])
                if len(recommendations) >= 4:
                    break
        if len(recommendations) >= 4:
            break

    # 3. Role-appropriate supplementary roadmap if fewer than 2 recommendations
    if len(recommendations) < 2:
        if primary_slug in ("backend", "frontend", "full stack", "devops", "qa"):
            fallback_slug = "system design"
        elif primary_slug == "product manager":
            fallback_slug = "ux design"
        elif primary_slug == "data analyst":
            fallback_slug = "sql"
        else:
            fallback_slug = "product manager"
        fb = ROADMAP_SH_SLUGS[fallback_slug]
        if fb["url"] not in seen_urls:
            recommendations.append({
                "title": fb["title"],
                "url": fb["url"],
                "icon": fb["icon"],
                "badge": "Interview Booster",
                "tag": fb["tag"],
                "reason": f"Strengthens adjacent skills highly valued in {role} interviews.",
                "action": "Review core frameworks, case studies, and practical checkpoints.",
                "time_estimate": "2 weeks",
            })

    return recommendations
