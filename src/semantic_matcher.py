"""
Semantic Matching module using SentenceTransformers / Scikit-Learn Cosine Similarity.
Provides context-aware semantic similarity scores between skills and job requirements.
"""

from typing import List, Tuple, Dict
import numpy as np

# Cache model instance globally
_model_cache = None

def get_sentence_transformer_model():
    """Load lightweight embedding model lazily."""
    global _model_cache
    if _model_cache is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model_cache = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            print(f"Warning: Could not load sentence-transformers model ({e}). Using TF-IDF fallback.")
            _model_cache = "FALLBACK"
    return _model_cache

def calculate_cosine_similarity(text1: str, text2: str) -> float:
    """Calculate cosine similarity between two text snippets."""
    if not text1 or not text2:
        return 0.0
        
    model = get_sentence_transformer_model()
    
    if model != "FALLBACK":
        try:
            embeddings = model.encode([text1, text2])
            vec1 = embeddings[0]
            vec2 = embeddings[1]
            dot = np.dot(vec1, vec2)
            norm = np.linalg.norm(vec1) * np.linalg.norm(vec2)
            if norm == 0:
                return 0.0
            return float(dot / norm)
        except Exception:
            pass
            
    # TF-IDF fallback matcher
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        vectorizer = TfidfVectorizer().fit_transform([text1, text2])
        vectors = vectorizer.toarray()
        return float(cosine_similarity([vectors[0]], [vectors[1]])[0][0])
    except Exception:
        # Simple token overlap fallback
        set1 = set(text1.lower().split())
        set2 = set(text2.lower().split())
        if not set1 or not set2:
            return 0.0
        return float(len(set1.intersection(set2)) / max(len(set1), len(set2)))

# Explicit Synonym & Category Alias Dictionary
SYNONYM_MAP = {
    "rest api": ["rest", "restful", "fastapi", "flask", "django", "express", "web service", "api"],
    "sql": ["postgresql", "postgres", "mysql", "sqlite", "oracle", "mssql"],
    "aws": ["amazon web services", "ec2", "s3", "lambda"],
    "azure": ["microsoft azure"],
    "gcp": ["google cloud", "google cloud platform"],
    "react": ["react.js", "reactjs"],
    "javascript": ["js", "es6"],
    "typescript": ["ts"]
}

def perform_semantic_skill_matching(candidate_skills: List[str], required_skills: List[str], threshold: float = 0.72) -> Dict[str, Any]:
    """
    Match candidate skills against required job skills using exact + semantic embedding matching.
    Handles skill synonyms (e.g., 'Flask' vs 'REST API', 'Postgres' vs 'SQL').
    """
    matched = []
    missing = []
    semantic_matches = []
    
    cand_lower_map = {s.lower(): s for s in candidate_skills}
    
    for req in required_skills:
        req_lower = req.lower()
        
        # 1. Direct exact match
        if req_lower in cand_lower_map:
            matched.append(req)
            continue
            
        # 2. Synonym & Alias dictionary match
        synonym_found = False
        aliases = SYNONYM_MAP.get(req_lower, [])
        for c_lower, c_orig in cand_lower_map.items():
            if c_lower in aliases or any(alias in c_lower for alias in aliases):
                matched.append(req)
                semantic_matches.append({"required": req, "candidate_skill": c_orig, "score": 0.90})
                synonym_found = True
                break
        if synonym_found:
            continue

        # 3. Substring match
        substr_match = False
        for c_lower, c_orig in cand_lower_map.items():
            if req_lower in c_lower or c_lower in req_lower:
                matched.append(req)
                semantic_matches.append({"required": req, "candidate_skill": c_orig, "score": 0.95})
                substr_match = True
                break
        if substr_match:
            continue
            
        # 4. Semantic embedding match (with higher similarity threshold 0.72)
        best_score = 0.0
        best_cand_skill = ""
        for c_orig in candidate_skills:
            score = calculate_cosine_similarity(req, c_orig)
            if score > best_score:
                best_score = score
                best_cand_skill = c_orig
                
        if best_score >= threshold:
            matched.append(req)
            semantic_matches.append({"required": req, "candidate_skill": best_cand_skill, "score": round(best_score, 2)})
        else:
            missing.append(req)
            
    return {
        "matched_skills": list(set(matched)),
        "missing_skills": list(set(missing)),
        "semantic_matches": semantic_matches
    }
