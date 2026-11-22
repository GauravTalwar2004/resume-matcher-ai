import urllib.parse
import re
from typing import List, Dict, Any, Optional

# Curated mapping of technologies and skills to official roadmap.sh guides
ROADMAP_SH_SLUGS: Dict[str, Dict[str, str]] = {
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
    "sql": {"title": "PostgreSQL & SQL Database Mastery", "url": "https://roadmap.sh/postgresql-dba", "icon": "🗄️", "tag": "Database Design"},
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
    # Replace slashes, pipes, ampersands, plus signs, brackets with spaces
    cleaned = re.sub(r'[/\\|&+*#()\[\]{}:;?]', ' ', str(text))
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned

def detect_role_from_text(jd_text: str, fallback: str = "Software Engineer") -> str:
    """Intelligently detects or extracts the primary job title from the job description."""
    jd_lower = jd_text.lower()[:800]  # Check first 800 chars where titles are listed
    
    role_patterns = [
        ("Senior Backend Engineer", ["senior backend", "lead backend", "staff backend", "sr. backend"]),
        ("Backend Engineer", ["backend engineer", "backend developer", "back-end developer", "backend software"]),
        ("Frontend Developer", ["frontend engineer", "frontend developer", "front-end developer", "react developer", "ui engineer"]),
        ("Full Stack Developer", ["full stack", "fullstack", "full-stack"]),
        ("DevOps & Cloud Engineer", ["devops engineer", "cloud engineer", "site reliability", "sre", "platform engineer"]),
        ("Data Scientist & AI Engineer", ["data scientist", "machine learning engineer", "ai engineer", "ml engineer"]),
        ("Cloud Solutions Architect", ["solutions architect", "cloud architect", "software architect"]),
        ("Mobile App Developer", ["ios developer", "android developer", "flutter developer", "react native"]),
        ("QA & Test Automation Engineer", ["qa engineer", "quality assurance", "test automation", "sdet"]),
    ]
    
    for title, patterns in role_patterns:
        if any(p in jd_lower for p in patterns):
            return title
            
    return fallback

def get_job_search_portals(role: str, top_skills: List[str], location: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Generates precision search links across top job portals matching the candidate's target role and skills.
    When location is omitted, platforms automatically utilize local/regional matching and remote openings.
    """
    clean_role = _sanitize_search_term(role) or "Software Engineer"
    
    # Pick top 2 most impactful skills for search accuracy
    clean_skills = [_sanitize_search_term(s) for s in top_skills if s and len(s) > 1]
    clean_skills = [s for s in clean_skills if s][:2]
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
    
    # Wellfound role path mapping
    wf_slug = "software-engineer"
    role_lower = clean_role.lower()
    if "backend" in role_lower:
        wf_slug = "backend-developer"
    elif "frontend" in role_lower:
        wf_slug = "frontend-developer"
    elif "full stack" in role_lower or "fullstack" in role_lower:
        wf_slug = "full-stack-developer"
    elif "devops" in role_lower or "cloud" in role_lower or "sre" in role_lower:
        wf_slug = "devops-engineer"
    elif "data" in role_lower or "machine learning" in role_lower or "ai" in role_lower:
        wf_slug = "data-scientist"
    elif "mobile" in role_lower or "ios" in role_lower or "android" in role_lower:
        wf_slug = "mobile-developer"
    elif "product" in role_lower:
        wf_slug = "product-manager"
    elif "qa" in role_lower or "test" in role_lower:
        wf_slug = "qa-engineer"
    
    portals = [
        {
            "name": "LinkedIn Jobs",
            "icon": "💼",
            "badge": "Top Pick • Direct Recruiters",
            "tagline": "Search 1-click Easy Apply openings matching your exact stack.",
            "url": f"https://www.linkedin.com/jobs/search/?keywords={encoded_full}{loc_param_linkedin}&sortBy=DD",
            "accent_color": "#0A66C2",
        },
        {
            "name": "Google Jobs Search",
            "icon": "🔍",
            "badge": "Aggregated Openings",
            "tagline": "Scrapes hiring portals, company career sites, and job boards live.",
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
            "tagline": "Direct contact with founders and CTOs without recruiter gatekeepers.",
            "url": f"https://wellfound.com/role/{wf_slug}",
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
            "tagline": "Top verified global remote engineering opportunities.",
            "url": f"https://remoteok.com/?search={encoded_full}",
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
    
    # 1. First, check role-based primary roadmap
    role_lower = role.lower()
    primary_slug = None
    if "backend" in role_lower:
        primary_slug = "backend"
    elif "frontend" in role_lower or "react" in role_lower:
        primary_slug = "frontend"
    elif "full stack" in role_lower or "fullstack" in role_lower:
        primary_slug = "full-stack"
    elif "devops" in role_lower or "cloud" in role_lower or "sre" in role_lower:
        primary_slug = "devops"
    elif "data" in role_lower or "ai" in role_lower or "ml" in role_lower:
        primary_slug = "ai-data-scientist"
    elif "architect" in role_lower or "system design" in role_lower:
        primary_slug = "system-design"
    else:
        primary_slug = "backend"
        
    if primary_slug in ROADMAP_SH_SLUGS:
        item = ROADMAP_SH_SLUGS[primary_slug]
        recommendations.append({
            "title": item["title"],
            "url": item["url"],
            "icon": item["icon"],
            "badge": "Recommended Foundation",
            "tag": item["tag"],
            "reason": f"Master the complete industry-standard milestones for a high-performing {role}.",
            "action": "Follow the step-by-step interactive tree to complete core prerequisites.",
            "time_estimate": "3 - 5 weeks"
        })
        seen_urls.add(item["url"])

    # 2. Check missing skills and target areas against roadmap.sh slugs
    combined_missing = []
    for s in missing_skills:
        combined_missing.append(s.lower())
    for gap in target_areas:
        area_str = getattr(gap, 'area', str(gap)).lower()
        combined_missing.append(area_str)
        
    for text in combined_missing:
        for slug, data in ROADMAP_SH_SLUGS.items():
            if slug in text and data["url"] not in seen_urls:
                recommendations.append({
                    "title": data["title"],
                    "url": data["url"],
                    "icon": data["icon"],
                    "badge": f"Fix Gap: {slug.title()}",
                    "tag": data["tag"],
                    "reason": f"This skill was identified as a critical gap for your target role. roadmap.sh provides an interactive path to master it.",
                    "action": f"Complete the hands-on checkpoints and build 1 verified GitHub project for {slug.title()}.",
                    "time_estimate": "1 - 2 weeks"
                })
                seen_urls.add(data["url"])
                if len(recommendations) >= 4:
                    break
        if len(recommendations) >= 4:
            break

    # 3. Always include System Design or Computer Science if fewer than 3 recommendations
    if len(recommendations) < 3:
        sd = ROADMAP_SH_SLUGS["system design"]
        if sd["url"] not in seen_urls:
            recommendations.append({
                "title": sd["title"],
                "url": sd["url"],
                "icon": sd["icon"],
                "badge": "Interview Booster",
                "tag": sd["tag"],
                "reason": "Top tech companies emphasize system scalability and architecture during senior technical rounds.",
                "action": "Study high-level caching, microservices, and load balancing diagrams.",
                "time_estimate": "2 weeks"
            })
            
    return recommendations
