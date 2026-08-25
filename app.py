"""
Main Streamlit Web Application for AI-Assisted Resume Screening & Candidate Matching System.
"""

import os
import glob
import pandas as pd
import plotly.express as px
import plotly.graph_objects as io_go
import streamlit as st
from dotenv import load_dotenv

# Import custom src modules
from src.resume_parser import extract_text
from src.jd_parser import extract_jd_requirements_heuristic
from src.ai_analyzer import (
    extract_candidate_info_ai,
    generate_ai_candidate_summary,
    generate_interview_questions
)
from src.scorer import calculate_candidate_score
from src.report_generator import generate_excel_report

load_dotenv()

# Page configuration & custom styling
st.set_page_config(
    page_title="AI Resume Screening System",
    page_icon="🧑‍💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS styling for polished dashboard aesthetics
st.markdown("""
<style>
    /* Metric Card Styling */
    .metric-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7), rgba(15, 23, 42, 0.8));
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #38bdf8;
        margin-top: 5px;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Skill Pill Badges */
    .badge-matched {
        background-color: rgba(34, 197, 94, 0.15);
        color: #4ade80;
        border: 1px solid rgba(34, 197, 94, 0.3);
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 0.82rem;
        display: inline-block;
        margin: 3px;
    }
    .badge-missing {
        background-color: rgba(239, 68, 68, 0.15);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.3);
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 0.82rem;
        display: inline-block;
        margin: 3px;
    }
    
    /* Status Badges */
    .status-strong {
        background-color: #166534; color: #bbf7d0; padding: 4px 8px; border-radius: 6px; font-weight: 600;
    }
    .status-recommended {
        background-color: #1e40af; color: #bfdbfe; padding: 4px 8px; border-radius: 6px; font-weight: 600;
    }
    .status-review {
        background-color: #9a3412; color: #ffedd5; padding: 4px 8px; border-radius: 6px; font-weight: 600;
    }
    .status-notaligned {
        background-color: #991b1b; color: #fecaca; padding: 4px 8px; border-radius: 6px; font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Sample JD presets
DEFAULT_JD_TEXT = """Software Engineer
Requirements:
- 2+ years of experience in software development
- Python, SQL, Git, REST APIs, Docker, Microservices
- Preferred: React, AWS, CI/CD
- Bachelor's Degree in Computer Science or related field
"""

def main():
    st.title("🧑‍💼 AI-Assisted Resume Screening & Candidate Matching")
    st.caption("Automated document parsing • Structured AI entity extraction • Deterministic explainable scoring • Semantic skill matching")

    # ------------------ SIDEBAR CONFIGURATION ------------------
    with st.sidebar:
        st.header("⚙️ Screening Configuration")
        
        # API Key management
        api_key_input = st.text_input(
            "OpenAI API Key (Optional)",
            type="password",
            value=os.getenv("OPENAI_API_KEY", ""),
            help="Provide your OpenAI API key for LLM summaries & interview question generation. If omitted, smart local heuristics will be used."
        )
        api_key = api_key_input.strip() if api_key_input.strip() else None

        st.markdown("---")
        st.subheader("📋 1. Job Description")
        jd_option = st.radio("Input Method", ["Paste / Edit JD", "Use Sample JD"], index=1)
        SAMPLE_JDS = {
            "Software Engineer (IT)": """Software Engineer
Requirements:
- 2+ years of experience in software development
- Python, SQL, Git, REST APIs, Docker, Microservices
- Preferred: React, AWS, CI/CD
- Bachelor's Degree in Computer Science or related field""",
            "Financial Analyst (Finance)": """Financial Analyst
Requirements:
- 4+ years experience in corporate financial modeling & valuation
- Advanced Excel, SQL, Financial Forecasting, Variance Analysis
- Preferred: CFA Certification, Power BI, Tableau
- Bachelor's Degree in Finance or Economics""",
            "Talent Acquisition Lead (HR)": """HR & Talent Acquisition Lead
Requirements:
- 3+ years technical recruiting & ATS management
- Candidate Sourcing, Workday, Onboarding, Labor Law Compliance
- Preferred: SHRM Certification, Performance Management
- Bachelor's Degree in HR or Psychology""",
            "Clinical Data Specialist (Healthcare)": """Clinical Data Specialist
Requirements:
- 4+ years health data analysis & HIPAA compliance
- EHR Systems (Epic/Cerner), Clinical Data Management, Medical Terminology
- Preferred: MD or Master's in Health Informatics""",
            "Mechanical Engineer (Engineering)": """Mechanical Design Engineer
Requirements:
- 5+ years mechanical design & prototyping
- SolidWorks, CAD, AutoCAD, FEA, ANSYS, GD&T
- Preferred: PE License, Robotics, Manufacturing Engineering"""
        }
        
        if jd_option == "Use Sample JD":
            jd_choice = st.selectbox("Select Target Role Preset", list(SAMPLE_JDS.keys()))
            jd_text = st.text_area("Job Description", value=SAMPLE_JDS[jd_choice], height=180)
        else:
            jd_text = st.text_area("Job Description", value="", placeholder="Paste Job Requirements here...", height=180)

        st.markdown("---")
        st.subheader("📄 2. Candidate Resumes")
        resume_source = st.radio("Resume Cohort", ["Upload Files", "Load Sample Cohort (5 Resumes)"], index=1)
        
        uploaded_files = []
        if resume_source == "Upload Files":
            uploaded_files = st.file_uploader(
                "Upload Resume Files (.pdf, .docx)",
                type=["pdf", "docx"],
                accept_multiple_files=True
            )

        st.markdown("---")
        st.subheader("⚖️ Scoring Weight Formula")
        w_skills = st.slider("Skills Overlap Weight", 0.0, 1.0, 0.50, 0.05)
        w_exp = st.slider("Experience Match Weight", 0.0, 1.0, 0.25, 0.05)
        w_edu = st.slider("Education Weight", 0.0, 1.0, 0.15, 0.05)
        w_cert = st.slider("Certifications & Role Weight", 0.0, 1.0, 0.10, 0.05)
        
        custom_weights = {
            "skills": w_skills,
            "experience": w_exp,
            "education": w_edu,
            "certifications": w_cert
        }
        
        run_screening = st.button("🚀 Run Candidate Screening", type="primary", use_container_width=True)

    # ------------------ MAIN SCREENING PIPELINE ------------------
    if run_screening or "screening_results" in st.session_state:
        
        if run_screening:
            if not jd_text.strip():
                st.error("Please provide a Job Description before running screening.")
                return

            # Determine resume files to process
            resumes_to_process = []
            
            if resume_source == "Upload Files":
                if not uploaded_files:
                    st.error("Please upload at least one resume PDF or DOCX file.")
                    return
                for f in uploaded_files:
                    text = extract_text(f, f.name)
                    if text:
                        resumes_to_process.append({"file_name": f.name, "text": text})
            else:
                # Load sample cohort from data/sample_resumes
                sample_files = glob.glob("data/sample_resumes/*.pdf") + glob.glob("data/sample_resumes/*.docx")
                if not sample_files:
                    st.warning("Sample resumes not found. Creating sample resumes now...")
                    from src.create_sample_data import generate_sample_resumes
                    generate_sample_resumes("data/sample_resumes")
                    sample_files = glob.glob("data/sample_resumes/*.pdf")
                    
                for path in sample_files:
                    file_name = os.path.basename(path)
                    text = extract_text(path, file_name)
                    if text:
                        resumes_to_process.append({"file_name": file_name, "text": text})

            with st.spinner(f"Extracting candidate profiles and analyzing {len(resumes_to_process)} resumes..."):
                # 1. Parse Job Description
                jd_requirements = extract_jd_requirements_heuristic(jd_text)

                # 2. Process Candidates
                candidate_results = []
                for res_item in resumes_to_process:
                    # Extract structured profile
                    profile = extract_candidate_info_ai(res_item["text"], res_item["file_name"], api_key=api_key)
                    
                    # Deterministic Scoring
                    score_details = calculate_candidate_score(profile, jd_requirements, custom_weights)
                    
                    # Generate AI Executive Summary
                    ai_summary = generate_ai_candidate_summary(
                        profile, jd_requirements, score_details["overall_score"],
                        score_details["matched_skills"], score_details["missing_skills"],
                        api_key=api_key
                    )
                    
                    candidate_results.append({
                        "file_name": res_item["file_name"],
                        "candidate_info": profile,
                        "score_details": score_details,
                        "ai_summary": ai_summary
                    })

                # Sort candidates by overall score descending
                candidate_results.sort(key=lambda x: x["score_details"]["overall_score"], reverse=True)
                
                st.session_state["screening_results"] = candidate_results
                st.session_state["jd_requirements"] = jd_requirements
                st.session_state["api_key"] = api_key

        # Load session state
        candidate_results = st.session_state["screening_results"]
        jd_requirements = st.session_state["jd_requirements"]
        api_key = st.session_state.get("api_key")

        # ------------------ RECRUITER METRICS OVERVIEW ------------------
        st.subheader("📊 Recruiter Overview Dashboard")
        m1, m2, m3, m4 = st.columns(4)
        
        top_score = candidate_results[0]["score_details"]["overall_score"] if candidate_results else 0
        avg_score = round(sum(c["score_details"]["overall_score"] for c in candidate_results) / len(candidate_results), 1) if candidate_results else 0
        recommended_cnt = sum(1 for c in candidate_results if c["score_details"]["overall_score"] >= 70.0)

        with m1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Total Applicants</div>
                <div class="metric-value">{len(candidate_results)}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with m2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Top Candidate Score</div>
                <div class="metric-value" style="color: #4ade80;">{top_score}%</div>
            </div>
            """, unsafe_allow_html=True)
            
        with m3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Average Match Score</div>
                <div class="metric-value">{avg_score}%</div>
            </div>
            """, unsafe_allow_html=True)

        with m4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Recommended Candidates</div>
                <div class="metric-value" style="color: #60a5fa;">{recommended_cnt}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ------------------ CANDIDATE RANKING TABLE & FILTERS ------------------
        t_col1, t_col2 = st.columns([3, 1])
        with t_col1:
            st.subheader("🏆 Candidate Rankings")
        with t_col2:
            # Excel export button
            excel_bytes = generate_excel_report(candidate_results, jd_requirements.get("job_title", "Position"))
            st.download_button(
                label="📥 Export Rankings to Excel",
                data=excel_bytes,
                file_name="Candidate_Screening_Report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        # Filter options
        filter_status = st.multiselect(
            "Filter by Candidate Recommendation Status",
            options=["Strong Match", "Recommended", "Review Required", "Not Aligned"],
            default=["Strong Match", "Recommended", "Review Required", "Not Aligned"]
        )

        filtered_candidates = [
            c for c in candidate_results 
            if c["score_details"]["status"] in filter_status
        ]

        # Render Rankings Summary Dataframe with preserved global rank
        table_rows = []
        for c in filtered_candidates:
            s = c["score_details"]
            info = c["candidate_info"]
            # Find original rank from overall candidate_results
            orig_rank = candidate_results.index(c) + 1
            table_rows.append({
                "Overall Rank": f"#{orig_rank}",
                "Candidate Name": info.get("candidate_name"),
                "Match Score": f"{s['overall_score']}%",
                "Status": s['status'],
                "Experience": f"{info.get('experience_years', 0)} yrs",
                "Matched Skills Count": len(s['matched_skills']),
                "Missing Skills Count": len(s['missing_skills'])
            })
            
        if table_rows:
            st.dataframe(pd.DataFrame(table_rows), use_container_width=True)
        else:
            st.info("No candidates match the selected filter.")

        st.markdown("---")

        # ------------------ CANDIDATE DEEP-DIVE INSPECTION ------------------
        st.subheader("🔍 Detailed Candidate Breakdown & AI Analysis")
        
        cand_names = [f"#{rank+1} - {c['candidate_info'].get('candidate_name')} ({c['score_details']['overall_score']}%)" for rank, c in enumerate(candidate_results)]
        selected_cand_idx = st.selectbox("Select Candidate to Inspect", range(len(cand_names)), format_func=lambda i: cand_names[i])
        
        if candidate_results and selected_cand_idx < len(candidate_results):
            cand = candidate_results[selected_cand_idx]
            c_info = cand["candidate_info"]
            s_det = cand["score_details"]
            
            d_col1, d_col2 = st.columns([2, 1])
            
            with d_col1:
                st.markdown(f"### **{c_info.get('candidate_name')}**")
                st.markdown(f"**Contact:** {c_info.get('email', 'N/A')} | {c_info.get('phone', 'N/A')} | **Education:** {c_info.get('education')}")
                st.markdown(f"**Previous Roles:** {', '.join(c_info.get('job_titles', ['Software Engineer']))}")

                st.markdown("#### 🤖 AI Executive Summary")
                st.info(cand["ai_summary"])

                # Skills pills representation
                st.markdown("#### 🛠️ Skills Analysis")
                s_matched_html = "".join([f'<span class="badge-matched">✓ {sk}</span>' for sk in s_det["matched_skills"]])
                s_missing_html = "".join([f'<span class="badge-missing">✗ {sk}</span>' for sk in s_det["missing_skills"]])
                
                st.markdown(f"**Matched Skills ({len(s_det['matched_skills'])}):**<br>{s_matched_html or 'None'}", unsafe_allow_html=True)
                st.markdown(f"**Missing / Gap Skills ({len(s_det['missing_skills'])}):**<br>{s_missing_html or 'None'}", unsafe_allow_html=True)

                if s_det.get("semantic_matches"):
                    st.markdown("<br>**🧠 Semantic Context Matches Identified:**", unsafe_allow_html=True)
                    for sm in s_det["semantic_matches"]:
                        st.caption(f"• Requirement **'{sm['required']}'** matched with resume context **'{sm['candidate_skill']}'** ({int(sm['score']*100)}% similarity)")

            with d_col2:
                # Score Breakdown Radar / Bar Chart
                st.markdown("#### 📈 Score Breakdown")
                breakdown = s_det["score_breakdown"]
                
                fig = px.bar(
                    x=list(breakdown.keys()),
                    y=list(breakdown.values()),
                    labels={'x': 'Category', 'y': 'Sub-score (%)'},
                    color=list(breakdown.values()),
                    color_continuous_scale='Viridis',
                    range_y=[0, 100]
                )
                fig.update_layout(height=280, showlegend=False, margin=dict(l=20, r=20, t=20, b=20))
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown(f"""
                <div style="background: rgba(30,41,59,0.5); padding: 12px; border-radius: 8px; border-left: 4px solid #38bdf8;">
                    <strong>Experience Alignment:</strong> Candidate (~{c_info.get('experience_years')} yrs) vs Target ({jd_requirements.get('experience_years', 1)} yrs required).
                </div>
                """, unsafe_allow_html=True)

            # Tailored Interview Questions Section
            st.markdown("---")
            with st.expander("❓ Generate Tailored Interview Questions for Candidate", expanded=False):
                if st.button("✨ Generate AI Interview Questions", key=f"btn_q_{selected_cand_idx}"):
                    with st.spinner("Generating targeted questions..."):
                        questions = generate_interview_questions(c_info, jd_requirements, s_det["missing_skills"], api_key=api_key)
                        for idx, q in enumerate(questions, 1):
                            st.markdown(f"**Q{idx}:** {q}")

    else:
        # Default Welcome view
        st.info("👋 Welcome! Click **'🚀 Run Candidate Screening'** in the sidebar to test the pipeline with pre-loaded sample resumes or upload your own files.")
        
        st.markdown("""
        ### 🌟 System Highlights & Features:
        1. **Deterministic & Hallucination-Free Scoring**: Evaluates candidate fit via transparent, customizable weighted logic.
        2. **Semantic Skill Matching**: Uses Sentence Embeddings to match skill concepts (e.g. matching *Flask REST microservices* to *REST API*).
        3. **Multi-Format Extraction**: Works with both `.pdf` and `.docx` candidate resumes.
        4. **Recruiter Command Center**: Visual dashboards, status tags, detailed score breakdowns, and 1-click Excel export.
        """)

if __name__ == "__main__":
    main()
