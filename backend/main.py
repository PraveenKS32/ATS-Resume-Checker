from fastapi import FastAPI, UploadFile, File, Form
from PyPDF2 import PdfReader
import io
import re

app = FastAPI(title="Qualification Check API")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # frontend localhost
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =================================================
# BASIC UTILITIES
# =================================================

def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9.\n ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return clean_text(text)

# =================================================
# COURSE NORMALIZATION (CORE LOGIC)
# =================================================

COURSE_GROUPS = {
    "MBA": ["mba", "master of business administration"],
    "MCA": ["mca", "master of computer applications"],
    "MTECH": ["m.tech", "mtech", "master of technology"],
    "MSC": ["msc", "master of science"],
    "BTECH": ["b.tech", "btech", "be", "b.e","bachelor of engineering", "bachelor of technology"],
    "BCA": ["bca", "bachelor of computer applications"],
    "BCOM": ["b.com", "bcom", "bachelor of commerce"],
    "BBA": ["bba", "bachelor of business administration"],
    "BA": ["ba", "bachelor of arts"]
}

GENERIC_TERMS = [
    "ug", "pg", "graduate", "graduates",
    "post graduate", "undergraduate",
    "any graduate",
    "any graduation",
    "any degree",
    "any ug",
    "any undergraduate",
    "any pg",
    "any post graduate",
    "graduate",
    "graduates",
    "undergraduate",
    "post graduate"
]

def extract_generic_qualification_from_jd(jd_text: str):
    jd_text = clean_text(jd_text)

    patterns = [
        r"any graduate",
        r"any graduation",
        r"any degree",
        r"any undergraduate",
        r"any post graduate",
        r"ug\s*:\s*any graduate",
        r"pg\s*:\s*any graduate"
    ]

    for p in patterns:
        match = re.search(p, jd_text)
        if match:
            return match.group(0).title()

    return "Any Graduate"



from datetime import datetime

MONTH_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12
}


SKILL_SYNONYMS = {

    # ======================
    # CORE TECH / CS SKILLS
    # ======================
    "git": ["git", "github", "gitlab", "bitbucket", "version control"],
    "sql": ["sql", "mysql", "postgresql", "postgres", "oracle"],
    "javascript": ["javascript", "js", "ecmascript"],
    "node.js": ["node", "node.js"],
    "react": ["react", "reactjs"],
    "next.js": ["next", "next.js"],
    "python": ["python"],
    "java": ["java"],
    "c++": ["c++"],
    "c": ["c"],
    "fastapi": ["fastapi"],
    "django": ["django"],
    "flask": ["flask"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure"],
    "gcp": ["gcp", "google cloud"],
    "mongodb": ["mongodb", "mongo"],
    "redis": ["redis"],
    "rest api": ["rest", "rest api", "restful"],
    "jwt": ["jwt", "json web token"],
    "oauth": ["oauth"],
    "ci/cd": ["ci/cd", "continuous integration", "continuous deployment"],

    # ======================
    # DATA / ANALYTICS (CS + COMMERCE)
    # ======================
    "data analysis": ["data analysis", "data analytics", "data analyst"],
    "excel": ["excel", "ms excel", "microsoft excel", "spreadsheets"],
    "power bi": ["power bi"],
    "tableau": ["tableau"],
    "statistics": ["statistics", "statistical analysis"],
    "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning"],
    "nlp": ["nlp", "natural language processing"],

    # ======================
    # MBA / MANAGEMENT SKILLS
    # ======================
    "project management": [
        "project management", "pmp", "project planning", "project coordination"
    ],
    "business analysis": [
        "business analysis", "business analyst", "requirement analysis"
    ],
    "product management": [
        "product management", "product manager", "product owner"
    ],
    "operations management": [
        "operations management", "operations", "process improvement"
    ],
    "strategic planning": [
        "strategic planning", "business strategy", "strategy"
    ],
    "stakeholder management": [
        "stakeholder management", "client management"
    ],
    "risk management": [
        "risk management", "risk analysis"
    ],

    # ======================
    # FINANCE / COMMERCE (BCom / MCom / MBA)
    # ======================
    "accounting": [
        "accounting", "financial accounting", "bookkeeping"
    ],
    "financial analysis": [
        "financial analysis", "financial modeling", "ratio analysis"
    ],
    "taxation": [
        "taxation", "gst", "income tax", "direct tax", "indirect tax"
    ],
    "auditing": [
        "auditing", "audit"
    ],
    "corporate finance": [
        "corporate finance"
    ],
    "budgeting": [
        "budgeting", "budget preparation"
    ],

    # ======================
    # MARKETING (MBA / BBA)
    # ======================
    "digital marketing": [
        "digital marketing", "online marketing"
    ],
    "seo": [
        "seo", "search engine optimization"
    ],
    "content marketing": [
        "content marketing", "content strategy"
    ],
    "social media marketing": [
        "social media marketing", "smm"
    ],
    "branding": [
        "branding", "brand management"
    ],
    "market research": [
        "market research", "marketing research"
    ],

    # ======================
    # HR / OPERATIONS
    # ======================
    "human resources": [
        "human resources", "hr", "talent management"
    ],
    "recruitment": [
        "recruitment", "hiring", "talent acquisition"
    ],
    "performance management": [
        "performance management", "appraisal"
    ],
    "payroll": [
        "payroll", "salary processing"
    ],

    # ======================
    # SOFT SKILLS (ALL DOMAINS)
    # ======================
    "communication": [
        "communication", "verbal communication", "written communication"
    ],
    "leadership": [
        "leadership", "team leadership"
    ],
    "problem solving": [
        "problem solving", "analytical thinking"
    ],
    "time management": [
        "time management", "prioritization"
    ],
    "teamwork": [
        "teamwork", "collaboration", "cross functional"
    ],
    "presentation skills": [
        "presentation", "presentation skills"
    ]
}

# =================================================
# COURSE EXTRACTION
# =================================================

def extract_course_groups(text: str):
    text = clean_text(text)
    found = set()

    for course, variants in COURSE_GROUPS.items():
        for v in variants:
            if re.search(rf"\b{re.escape(v)}\b", text):
                found.add(course)

    return found


def jd_has_specific_course(text: str):
    text = clean_text(text)

    for variants in COURSE_GROUPS.values():
        for v in variants:
            # word-boundary match only
            if re.search(rf"\b{re.escape(v)}\b", text):
                return True

    return False



def jd_is_generic_only(text: str):
    text = clean_text(text)
    return any(g in text for g in GENERIC_TERMS) and not jd_has_specific_course(text)




def extract_jd_skill_concepts(jd_text: str):
    """
    Extract skills dynamically from JD using synonym concepts.
    """
    jd_text = clean_text(jd_text)
    found = set()

    for concept, variants in SKILL_SYNONYMS.items():
        for v in variants:
            if re.search(rf"\b{re.escape(v)}\b", jd_text):
                found.add(concept)

    return found

# =================================================
# EXTRACT COMPLETION DATE FROM RESUME
# =================================================

def extract_completion_date(resume_text: str):
    text = resume_text.lower()

    # Detect "present / pursuing / ongoing"
    if any(k in text for k in ["present", "pursuing", "ongoing", "currently"]):
        return {
            "status": "STUDYING",
            "year": None,
            "month": None
        }

    # Extract years
    years = [int(y) for y in re.findall(r"(20[0-3][0-9])", text)]
    if not years:
        return None

    completion_year = max(years)

    # Extract month if available
    month = None
    for m in MONTH_MAP:
        if m in text:
            month = MONTH_MAP[m]
            break

    return {
        "status": "COMPLETED",
        "year": completion_year,
        "month": month
    }

def extract_resume_skill_concepts(resume_text: str):
    resume_text = clean_text(resume_text)
    found = set()

    for concept, variants in SKILL_SYNONYMS.items():
        for v in variants:
            if re.search(rf"\b{re.escape(v)}\b", resume_text):
                found.add(concept)

    return found

# =================================================
# EXTRACT JD TARGET YEAR
# =================================================

def extract_jd_year(jd_text: str):
    years = [int(y) for y in re.findall(r"(20[0-3][0-9])", jd_text)]
    return max(years) if years else None

# =================================================
# QUALIFICATION COMPARISON (FINAL)
# =================================================

def compare_qualification(jd_text: str, resume_text: str):
    jd_text = clean_text(jd_text)
    resume_text = clean_text(resume_text)

    # ✅ CASE 1: JD allows any graduate (HIGHEST PRIORITY)
    if jd_is_generic_only(jd_text):
        return {
            "eligible": True,
            "jd_qualification": extract_generic_qualification_from_jd(jd_text),
            "your_qualification": " | ".join(extract_course_groups(resume_text)) or "Not Found",
            "status": "ELIGIBLE"
        }

    # ✅ CASE 2: JD does not mention qualification
    if not jd_has_specific_course(jd_text):
        return {
            "eligible": True,
            "jd_qualification": "Not Specified",
            "your_qualification": " | ".join(extract_course_groups(resume_text)) or "Not Found",
            "status": "ELIGIBLE"
        }

    # ✅ CASE 3: JD mentions specific course(s)
    jd_courses = extract_course_groups(jd_text)
    resume_courses = extract_course_groups(resume_text)

    if not resume_courses:
        return {
            "eligible": False,
            "jd_qualification": " | ".join(jd_courses),
            "your_qualification": "Not Found",
            "status": "NOT ELIGIBLE"
        }

    if jd_courses.intersection(resume_courses):
        return {
            "eligible": True,
            "jd_qualification": " | ".join(jd_courses),
            "your_qualification": " | ".join(resume_courses),
            "status": "ELIGIBLE"
        }

    return {
        "eligible": False,
        "jd_qualification": " | ".join(jd_courses),
        "your_qualification": " | ".join(resume_courses),
        "status": "NOT ELIGIBLE"
    }

# =================================================
# PASSOUT YEAR ELIGIBILITY CHECK
# =================================================

def check_passout_year(jd_text: str, resume_text: str):
    jd_year = extract_jd_year(jd_text)
    resume_info = extract_completion_date(resume_text)
    current_year = datetime.now().year

    # JD does not specify year
    if jd_year is None:
        return {
            "eligible": True,
            "jd_year": "All Students",
            "resume_year": (
                resume_info["year"]
                if resume_info and resume_info["status"] == "COMPLETED"
                else "Still Studying"
            )
        }

    # Resume year not found
    if not resume_info:
        return {
            "eligible": True,
            "jd_year": jd_year,
            "resume_year": "Not Found"
        }

    # Still studying
    if resume_info["status"] == "STUDYING":
        if current_year <= jd_year:
            return {
                "eligible": True,
                "jd_year": jd_year,
                "resume_year": "Still Studying"
            }
        else:
            return {
                "eligible": False,
                "jd_year": jd_year,
                "resume_year": "Still Studying"
            }

    # Completed
    completion_year = resume_info["year"]

    if completion_year <= jd_year:
        return {
            "eligible": True,
            "jd_year": jd_year,
            "resume_year": completion_year
        }

    return {
        "eligible": False,
        "jd_year": jd_year,
        "resume_year": completion_year
    }


def skill_gate(jd_text: str, resume_text: str):
    jd_skills = extract_jd_skill_concepts(jd_text)
    resume_skills = extract_resume_skill_concepts(resume_text)

    if not jd_skills:
        return {
            "score": 0,
            "matched": [],
            "missing": []
        }

    matched = sorted(jd_skills & resume_skills)
    missing = sorted(jd_skills - resume_skills)

    score = round((len(matched) / len(jd_skills)) * 100, 2)

    return {
        "score": score,
        "matched": matched,
        "missing": missing
    }

# =================================================
# API ENDPOINT
# =================================================

@app.post("/qualification-check")
async def qualification_check(
    jd_text: str = Form(...),
    resume_file: UploadFile = File(...)
):
    resume_text = extract_text_from_pdf(await resume_file.read())

    education_qualification_result = compare_qualification(jd_text, resume_text)
    education_Passout_result = check_passout_year(jd_text,resume_text)

    result = skill_gate(jd_text, resume_text)
    return {
        "JD_Qualification": education_qualification_result["jd_qualification"],
        "Your_Qualification": education_qualification_result["your_qualification"],
        "Education_Status": education_qualification_result["status"],

        "JD_Passout_Year": education_Passout_result["jd_year"],
        "Your_Passout_Year": education_Passout_result["resume_year"],
        "Eligibility": "ELIGIBLE" if education_Passout_result["eligible"] else "NOT ELIGIBLE",

        "Skill_Matching_Score": result["score"],
        "Matched_Skills": result["matched"],
        "Missing_Skills": result["missing"]
    }

    
