"""
Deterministic & Explainable Scoring Engine module.
Calculates transparent candidate match scores without LLM hallucinations.
"""

from typing import Dict, Any, List
from src.semantic_matcher import perform_semantic_skill_matching, calculate_cosine_similarity

# Default scoring weights according to spec
DEFAULT_WEIGHTS = {
    "skills": 0.50,
    "experience": 0.25,
    "education": 0.15,
    "certifications": 0.10
}

def calculate_candidate_score(
    candidate_profile: Dict[str, Any],
    jd_requirements: Dict[str, Any],
    custom_weights: Dict[str, float] = None
) -> Dict[str, Any]:
    """
    Calculate deterministic, explainable match score.
    Formula:
    Match Score = (Skill Score * W_skills) + (Exp Score * W_exp) + (Edu Score * W_edu) + (Cert Score * W_cert)
    """
    raw_weights = custom_weights or DEFAULT_WEIGHTS
    total_w = sum(raw_weights.values()) if raw_weights else 1.0
    if total_w <= 0:
        total_w = 1.0
    weights = {k: v / total_w for k, v in raw_weights.items()}
    
    # 1. Skill Score (50%)
    req_skills = jd_requirements.get("required_skills", [])
    pref_skills = jd_requirements.get("preferred_skills", [])
    cand_skills = candidate_profile.get("skills", [])
    
    match_res = perform_semantic_skill_matching(cand_skills, req_skills)
    matched_req = match_res["matched_skills"]
    missing_req = match_res["missing_skills"]
    
    if req_skills:
        skill_score = (len(matched_req) / len(req_skills)) * 100.0
    else:
        skill_score = 100.0
        
    # Bonus for preferred skills
    if pref_skills:
        pref_match_res = perform_semantic_skill_matching(cand_skills, pref_skills)
        bonus = (len(pref_match_res["matched_skills"]) / len(pref_skills)) * 10.0
        skill_score = min(100.0, skill_score + bonus)
        
    # 2. Experience Score (25%)
    req_exp = float(jd_requirements.get("experience_years", 1.0))
    cand_exp = float(candidate_profile.get("experience_years", 0.0))
    
    if req_exp <= 0:
        exp_score = 100.0
    elif cand_exp >= req_exp:
        # Full score if candidate meets/exceeds requirement
        exp_score = 100.0
    else:
        # Proportional partial score
        exp_score = (cand_exp / req_exp) * 100.0

    # 3. Education Score (15%)
    req_edu = jd_requirements.get("education", "Bachelor's Degree").lower()
    cand_edu = candidate_profile.get("education", "Bachelor's Degree").lower()
    
    edu_levels = {"phd": 4, "master": 3, "bachelor": 2, "diploma": 1}
    
    req_level = 2
    for k, v in edu_levels.items():
        if k in req_edu:
            req_level = v
            break
            
    cand_level = 2
    for k, v in edu_levels.items():
        if k in cand_edu:
            cand_level = v
            break
            
    if cand_level >= req_level:
        edu_score = 100.0
    else:
        edu_score = 60.0

    # 4. Certifications & Title Match Score (10%)
    cand_certs = candidate_profile.get("certifications", [])
    cand_titles = candidate_profile.get("job_titles", [])
    jd_title = jd_requirements.get("job_title", "")
    
    cert_score = 50.0
    if cand_certs:
        cert_score += 25.0
        
    title_sim = calculate_cosine_similarity(" ".join(cand_titles), jd_title)
    if title_sim >= 0.4:
        cert_score += 25.0
        
    cert_score = min(100.0, cert_score)

    # Calculate Weighted Final Overall Match Score
    overall_score = (
        (skill_score * weights["skills"]) +
        (exp_score * weights["experience"]) +
        (edu_score * weights["education"]) +
        (cert_score * weights["certifications"])
    )
    
    overall_score = round(overall_score, 1)
    
    # Recruiter status classification
    if overall_score >= 85.0:
        status = "Strong Match"
        badge_color = "green"
    elif overall_score >= 70.0:
        status = "Recommended"
        badge_color = "blue"
    elif overall_score >= 50.0:
        status = "Review Required"
        badge_color = "orange"
    else:
        status = "Not Aligned"
        badge_color = "red"

    return {
        "overall_score": overall_score,
        "status": status,
        "badge_color": badge_color,
        "score_breakdown": {
            "Skills": round(skill_score, 1),
            "Experience": round(exp_score, 1),
            "Education": round(edu_score, 1),
            "Certifications & Role": round(cert_score, 1)
        },
        "matched_skills": matched_req,
        "missing_skills": missing_req,
        "semantic_matches": match_res.get("semantic_matches", []),
        "cand_exp": cand_exp,
        "req_exp": req_exp
    }
