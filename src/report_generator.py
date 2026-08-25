"""
Report Generator module for exporting candidate screening rankings to Excel and CSV formats.
"""

import io
from typing import List, Dict, Any
import pandas as pd

def generate_excel_report(candidate_results: List[Dict[str, Any]], jd_title: str) -> bytes:
    """Generate downloadable Excel file containing candidate ranking audit sheets."""
    
    rows = []
    for rank, res in enumerate(candidate_results, 1):
        c = res["candidate_info"]
        s = res["score_details"]
        
        rows.append({
            "Rank": rank,
            "Candidate Name": c.get("candidate_name", "Unknown"),
            "Overall Match Score (%)": s.get("overall_score", 0),
            "Status": s.get("status", "Review"),
            "Years Experience": c.get("experience_years", 0),
            "Matched Skills": ", ".join(s.get("matched_skills", [])),
            "Missing Skills": ", ".join(s.get("missing_skills", [])),
            "Skill Score": s.get("score_breakdown", {}).get("Skills", 0),
            "Experience Score": s.get("score_breakdown", {}).get("Experience", 0),
            "Education Score": s.get("score_breakdown", {}).get("Education", 0),
            "Education Degree": c.get("education", "N/A"),
            "Email": c.get("email", "N/A"),
            "Phone": c.get("phone", "N/A"),
            "AI Executive Summary": res.get("ai_summary", "")
        })
        
    df = pd.DataFrame(rows)
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name="Candidate Rankings", index=False)
        
        # Add summary metadata tab
        metadata_df = pd.DataFrame([{
            "Job Title": jd_title,
            "Total Candidates Screened": len(candidate_results),
            "Top Score": df["Overall Match Score (%)"].max() if not df.empty else 0,
            "Average Score": round(df["Overall Match Score (%)"].mean(), 1) if not df.empty else 0
        }])
        metadata_df.to_excel(writer, sheet_name="Screening Overview", index=False)
        
    return output.getvalue()
