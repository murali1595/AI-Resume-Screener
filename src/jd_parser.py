"""
Module for parsing job descriptions into structured requirements.
"""

import re
from typing import List, Dict, Any

COMMON_SKILLS_DB = [
    # Technical & Data Science
    "Python", "Java", "C++", "C#", "JavaScript", "TypeScript", "React", "Angular", "Vue", "Node.js",
    "Express", "Django", "Flask", "FastAPI", "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis",
    "Git", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "CI/CD", "Linux", "REST API", "GraphQL",
    "Microservices", "Machine Learning", "Deep Learning", "NLP", "Pandas", "NumPy", "PyTorch",
    "TensorFlow", "Scikit-Learn", "HTML", "CSS", "Tailwind", "Agile", "Jira", "Spark", "Hadoop",
    "Tableau", "Power BI", "Snowflake", "ETL", "Kafka", "Unit Testing", "System Design",
    "Automation Testing", "Selenium", "Solidity", "Blockchain", "Informatica",
    
    # Business, Finance, HR & Healthcare (Kaggle Dataset Top Keywords)
    "Financial Modeling", "Valuation", "Accounting", "Variance Analysis", "Forecasting",
    "Technical Recruiting", "ATS", "Workday", "Greenhouse", "Onboarding", "Labor Law",
    "Clinical Data Management", "EHR", "Epic", "Cerner", "HIPAA Compliance", "Biostatistics",
    "SolidWorks", "CAD", "AutoCAD", "FEA", "ANSYS", "GD&T", "Robotics", "Manufacturing"
]

def extract_jd_requirements_heuristic(jd_text: str) -> Dict[str, Any]:
    """Fallback heuristic parser to extract structured requirements from JD text."""
    text_lower = jd_text.lower()
    
    # Extract skills
    found_skills = []
    for skill in COMMON_SKILLS_DB:
        # Regex word boundary search
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
            
    # Extract experience years required
    exp_match = re.search(r'(\d+)\+?\s*(?:-\s*(\d+))?\s*(?:years?|yrs?)\b', text_lower)
    exp_years = 1.0
    if exp_match:
        exp_years = float(exp_match.group(1))
        
    # Minimum education degree
    education = "Bachelor's Degree"
    if "master" in text_lower or "m.tech" in text_lower or "ms" in text_lower:
        education = "Master's Degree"
    elif "phd" in text_lower or "doctorate" in text_lower:
        education = "PhD"
        
    # Standard split of required vs preferred skills
    required_skills = found_skills[:max(3, int(len(found_skills)*0.7))] if found_skills else ["Python", "SQL", "Git"]
    preferred_skills = found_skills[len(required_skills):]
    
    # Title extraction
    title = "Software Engineer"
    lines = [line.strip() for line in jd_text.split('\n') if line.strip()]
    if lines:
        for line in lines[:5]:
            if any(kw in line.lower() for kw in ["engineer", "developer", "analyst", "data", "manager", "specialist"]):
                title = line
                break

    return {
        "job_title": title,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "experience_years": exp_years,
        "education": education,
        "raw_text": jd_text
    }
