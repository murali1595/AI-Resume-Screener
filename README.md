# AI-Assisted Resume Screening & Candidate Matching System

An end-to-end, production-ready AI application for recruiters and hiring teams that parses candidate resumes (PDF/DOCX), extracts structured skills and work experience, performs semantic requirement matching, and generates deterministic, explainable candidate rankings with executive AI summaries and tailored interview questions.

---

## 🌟 Key Features

- **Document Parsing**: Extracts text from `.pdf` and `.docx` resume files cleanly using PyMuPDF and `python-docx`.
- **Deterministic Explainable Scoring Engine**: Eliminates LLM scoring variance by using customizable weighted logic:
  - **Skills Overlap**: 50%
  - **Experience Alignment**: 25%
  - **Education**: 15%
  - **Certifications & Title Match**: 10%
- **Semantic Skill & Context Matching**: Uses `SentenceTransformers` (`all-MiniLM-L6-v2`) and Cosine Similarity to recognize synonyms (e.g. matching *"Flask REST APIs"* to *"REST API"*).
- **Executive AI Summaries**: Generates recruiter-facing candidate summaries and 4 tailored technical/behavioral interview questions per applicant.
- **Recruiter Overview Dashboard**: Built with Streamlit & Plotly featuring metric cards, status badges (`Strong Match`, `Recommended`, `Review Required`), filterable rankings, and score breakdown charts.
- **1-Click Excel Export**: Downloads structured audit spreadsheets with candidate contact details, matched/missing skill breakdowns, and score matrices.
- **Offline & Cloud Ready**: Seamlessly runs with OpenAI API keys or completely offline using intelligent heuristic fallback extractors.

---

## 🏗️ Architecture

```text
               JOB DESCRIPTION & RESUMES (PDF/DOCX)
                                 │
                                 ▼
                     Document Text Extractor
                 (PyMuPDF / python-docx Parsers)
                                 │
                                 ▼
                    Structured Entity Extractor
             (Pydantic / OpenAI LLM / Local Fallback)
                                 │
                                 ▼
                     Semantic Matching Engine
              (SentenceTransformers Embedding Vector)
                                 │
                                 ▼
                    Deterministic Scoring Engine
             (Skills: 50% | Exp: 25% | Edu: 15% | Cert: 10%)
                                 │
                                 ▼
                   Recruiter Dashboard (Streamlit)
       ┌─────────────────────────┼─────────────────────────┐
       ▼                         ▼                         ▼
Rankings Table           Score Breakdown           Excel Audit Export
```

---

## 🚀 Quick Start Guide

### 1. Installation

```bash
# Clone or navigate to the project directory
cd d:/AI-Resume-Screener

# Install required packages
py -m pip install -r requirements.txt
```

### 2. Generate Sample Cohort (Optional)

```bash
py d:/AI-Resume-Screener/src/create_sample_data.py
```

### 3. Run the Web Application

```bash
py -m streamlit run app.py
```

Open your browser at [http://localhost:8501](http://localhost:8501).

---

## 📁 Repository Structure

```text
d:/AI-Resume-Screener/
│
├── app.py                      # Main Streamlit web dashboard
├── requirements.txt            # Python package dependencies
├── README.md                   # Project documentation
├── .env.example                # Environment variables template
│
├── src/                        # Core application modules
│   ├── __init__.py
│   ├── resume_parser.py        # PDF and DOCX text extraction
│   ├── jd_parser.py            # Job description requirement parser
│   ├── ai_analyzer.py          # LLM entity extraction & summary generator
│   ├── semantic_matcher.py     # Sentence embedding & cosine similarity
│   ├── scorer.py               # Deterministic scoring algorithm
│   ├── report_generator.py     # Excel spreadsheet report exporter
│   └── create_sample_data.py   # Generator for synthetic sample resumes
│
└── data/
    └── sample_resumes/         # Pre-loaded PDF resume cohort
```

---

## 🛠️ Tech Stack

- **Frontend / Dashboard**: Streamlit, Plotly
- **Data Processing**: Pandas, OpenPyXL, Scikit-Learn, NumPy
- **Document Parsing**: PyMuPDF (`fitz`), `python-docx`
- **NLP & AI**: SentenceTransformers (`all-MiniLM-L6-v2`), OpenAI API, Pydantic
