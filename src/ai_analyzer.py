"""
AI Information Extractor and Summary Generator module.
Supports OpenAI API with seamless local heuristic fallback.
"""

import json
import os
import re
from typing import Dict, Any, List
from pydantic import BaseModel, Field

from src.jd_parser import COMMON_SKILLS_DB

class CandidateProfile(BaseModel):
    candidate_name: str = Field(description="Name of the candidate")
    email: str = Field(default="", description="Email address")
    phone: str = Field(default="", description="Phone number")
    skills: List[str] = Field(default_factory=list, description="Extracted technical and soft skills")
    experience_years: float = Field(default=0.0, description="Total estimated years of relevant work experience")
    education: str = Field(default="Not specified", description="Highest degree or field of study")
    certifications: List[str] = Field(default_factory=list, description="Certifications or courses")
    job_titles: List[str] = Field(default_factory=list, description="Previous job titles")
    raw_summary: str = Field(default="", description="Brief background overview")

def extract_candidate_info_heuristic(resume_text: str, file_name: str) -> Dict[str, Any]:
    """Heuristic fallback candidate text extractor."""
    lines = [l.strip() for l in resume_text.split('\n') if l.strip()]
    
    # Candidate name guessing
    name = os.path.splitext(file_name)[0].replace('_', ' ').replace('-', ' ').title()
    if lines and len(lines[0].split()) <= 4 and not any(char in lines[0] for char in ['@', 'http', ':']):
        name = lines[0]
        
    # Email & Phone extraction
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', resume_text)
    email = email_match.group(0) if email_match else ""
    
    phone_match = re.search(r'\(?\+?\d{1,3}\)?[-.\s]?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}', resume_text)
    phone = phone_match.group(0) if phone_match else ""
    
    # Skill extraction
    text_lower = resume_text.lower()
    found_skills = []
    for skill in COMMON_SKILLS_DB:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
            
    # Experience years estimation
    exp_years = 0.0
    year_matches = re.findall(r'\b(19\d\d|20\d\d)\b', resume_text)
    if year_matches:
        years = sorted([int(y) for y in year_matches])
        if len(years) >= 2:
            span = years[-1] - years[0]
            if 0 < span <= 30:
                exp_years = float(span)
    
    if exp_years == 0.0:
        exp_match = re.search(r'(\d+)\+?\s*(?:years?|yrs?)\b', text_lower)
        if exp_match:
            exp_years = float(exp_match.group(1))

    # Education
    education = "Bachelor's Degree"
    if "master" in text_lower or "m.tech" in text_lower or "m.s" in text_lower:
        education = "Master's Degree"
    elif "phd" in text_lower or "doctorate" in text_lower:
        education = "PhD"
    elif "bachelor" in text_lower or "b.tech" in text_lower or "b.s" in text_lower:
        education = "Bachelor's Degree"

    # Previous titles
    titles = []
    for title_kw in ["Software Engineer", "Developer", "Data Scientist", "System Analyst", "Full Stack Developer", "Backend Engineer", "DevOps Engineer"]:
        if title_kw.lower() in text_lower:
            titles.append(title_kw)

    return {
        "candidate_name": name,
        "email": email,
        "phone": phone,
        "skills": found_skills,
        "experience_years": exp_years if exp_years > 0 else 2.0,
        "education": education,
        "certifications": ["Certified Professional"] if "certified" in text_lower else [],
        "job_titles": titles or ["Software Engineer"],
        "raw_summary": resume_text[:300] + "..."
    }

# In-memory extraction cache to optimize API costs (MD5 -> Profile)
_EXTRACTION_CACHE: Dict[str, Dict[str, Any]] = {}

def extract_candidate_info_ai(resume_text: str, file_name: str, api_key: str = None) -> Dict[str, Any]:
    """Extract candidate profile using OpenAI API with caching and fallback to heuristic extractor."""
    import hashlib
    content_hash = hashlib.md5((file_name + resume_text[:1000]).encode('utf-8')).hexdigest()
    
    if content_hash in _EXTRACTION_CACHE:
        return _EXTRACTION_CACHE[content_hash]

    api_key = api_key or os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        profile = extract_candidate_info_heuristic(resume_text, file_name)
        _EXTRACTION_CACHE[content_hash] = profile
        return profile
        
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        prompt = f"""
        Extract structured information from the following candidate resume text.
        Return ONLY a valid JSON object matching this schema:
        {{
            "candidate_name": "string",
            "email": "string",
            "phone": "string",
            "skills": ["string"],
            "experience_years": float,
            "education": "string",
            "certifications": ["string"],
            "job_titles": ["string"],
            "raw_summary": "string"
        }}

        Resume Text:
        {resume_text[:4000]}
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        data = json.loads(response.choices[0].message.content)
        _EXTRACTION_CACHE[content_hash] = data
        return data
    except Exception as e:
        print(f"AI Extraction fallback triggered ({e})")
        profile = extract_candidate_info_heuristic(resume_text, file_name)
        _EXTRACTION_CACHE[content_hash] = profile
        return profile

def generate_ai_candidate_summary(candidate_info: Dict[str, Any], jd_info: Dict[str, Any], match_score: float, matched_skills: List[str], missing_skills: List[str], api_key: str = None) -> str:
    """Generate concise recruiter-facing executive summary."""
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    
    name = candidate_info.get("candidate_name", "Candidate")
    exp = candidate_info.get("experience_years", 0)
    
    if not api_key:
        # Heuristic quality summary
        matched_str = ", ".join(matched_skills[:4]) if matched_skills else "None"
        missing_str = ", ".join(missing_skills[:3]) if missing_skills else "None"
        return (
            f"**{name}** achieves a **{match_score}% match score**. "
            f"Demonstrates ~{exp} years of relevant industry experience. "
            f"Strong alignment in core competencies ({matched_str}). "
            f"Key skill gap identified in: {missing_str}."
        )

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = f"""
        Write a concise, professional 3-sentence executive summary for recruiter candidate review.
        
        Candidate: {name}
        Job Title Target: {jd_info.get('job_title', 'Role')}
        Overall Score: {match_score}%
        Experience: {exp} years
        Matched Skills: {', '.join(matched_skills)}
        Missing Skills: {', '.join(missing_skills)}
        """
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        return response.choices[0].message.content.strip()
    except Exception:
        matched_str = ", ".join(matched_skills[:4]) if matched_skills else "None"
        missing_str = ", ".join(missing_skills[:3]) if missing_skills else "None"
        return f"**{name}** scored **{match_score}%**. Experience: ~{exp} years. Key strengths: {matched_str}. Gap areas: {missing_str}."

def generate_interview_questions(candidate_info: Dict[str, Any], jd_info: Dict[str, Any], missing_skills: List[str], api_key: str = None) -> List[str]:
    """Generate tailored interview questions based on candidate profile and missing skills."""
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    missing_str = ", ".join(missing_skills) if missing_skills else "general tech stack"
    
    if not api_key:
        return [
            f"Can you walk us through a recent project where you utilized {candidate_info.get('skills', ['Python'])[0] if candidate_info.get('skills') else 'your technical skills'}?",
            f"How would you approach acquiring proficiency in {missing_skills[0] if missing_skills else 'new tools'} required for this role?",
            f"With your ~{candidate_info.get('experience_years', 1)} years of experience, describe how you debug complex production issues.",
            "Explain your process for collaborating with cross-functional development teams."
        ]
        
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = f"""
        Generate 4 technical and behavioral interview questions tailored for candidate {candidate_info.get('candidate_name')}.
        Role: {jd_info.get('job_title')}
        Identify questions to test their matched skills ({', '.join(candidate_info.get('skills', []))}) and probe into missing skills ({missing_str}).
        Return JSON list of strings: ["q1", "q2", "q3", "q4"]
        """
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            response_format={"type": "json_object"}
        )
        res = json.loads(response.choices[0].message.content)
        return res.get("questions", res) if isinstance(res, dict) else res
    except Exception:
        return [
            f"Can you detail your experience with {candidate_info.get('skills', ['core tech'])[0]}?",
            f"How do you plan to bridge the gap in {missing_skills[0] if missing_skills else 'missing requirements'}?",
            "Describe a challenging system architecture task you completed."
        ]
