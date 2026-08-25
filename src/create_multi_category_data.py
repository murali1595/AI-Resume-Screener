"""
Multi-Domain Sample Resume Generator representing diverse job categories
from datasets like the Kaggle Resume Dataset (IT, Finance, HR, Healthcare, Engineering).
"""

import os
import pymupdf

MULTI_CATEGORY_RESUMES = [
    {
        "filename": "IT_Alex_Rivera_Software_Engineer.pdf",
        "category": "Information-Technology",
        "text": """
        ALEX RIVERA
        Senior Software Engineer
        alex.rivera@email.com | (555) 019-2831 | San Francisco, CA

        SUMMARY
        Senior Software Engineer with 5+ years of experience specializing in Python, SQL, REST APIs, Microservices, Git, and Docker.

        SKILLS
        Technical: Python, SQL, JavaScript, FastAPI, Django, Flask, PostgreSQL, Redis, Git, Docker, AWS, Microservices

        EXPERIENCE
        Senior Backend Engineer | TechCorp Inc. (2023 - Present)
        - Designed and deployed high-performance Python REST APIs handling 10M+ daily requests.
        - Managed PostgreSQL database schemas, indexing, and SQL queries for microservice backends.
        - Standardized Git branching strategies and Docker container deployment pipelines.

        EDUCATION
        B.Tech in Computer Science & Engineering - UC Berkeley
        """
    },
    {
        "filename": "Finance_Sophia_Chen_Financial_Analyst.pdf",
        "category": "Finance",
        "text": """
        SOPHIA CHEN, CFA
        Senior Financial Analyst
        sophia.chen@email.com | (555) 832-1092 | New York, NY

        SUMMARY
        Financial Analyst with 6 years experience in corporate financial modeling, budget forecasting, variance analysis, and SQL data analytics.

        SKILLS
        Financial: Financial Modeling, Valuation, Forecasting, Excel (VBA, Pivot Tables), Accounting, Variance Analysis
        Technical: SQL, Power BI, Tableau, Python for Finance

        EXPERIENCE
        Lead Financial Analyst | Capital Global Management (2021 - Present)
        - Built automated 3-statement financial models predicting quarterly revenues with 97% precision.
        - Performed discounted cash flow (DCF) valuations for $50M+ M&A acquisitions.
        - Extracted financial datasets using SQL for executive dashboard reporting.

        EDUCATION
        B.S. in Finance & Economics - NYU Stern School of Business
        Chartered Financial Analyst (CFA)
        """
    },
    {
        "filename": "HR_Elena_Rostova_Talent_Acquisition.pdf",
        "category": "HR",
        "text": """
        ELENA ROSTOVA
        Human Resources & Talent Acquisition Lead
        elena.rostova@email.com | (555) 472-8819 | Chicago, IL

        SUMMARY
        HR Professional with 4+ years experience in technical recruiting, employee relations, onboarding, ATS management, and performance reviews.

        SKILLS
        HR: Technical Recruiting, Applicant Tracking Systems (Workday, Greenhouse), Onboarding, Compensation & Benefits, Labor Law Compliance, Performance Management

        EXPERIENCE
        Talent Acquisition Manager | Apex Workforce Inc. (2022 - Present)
        - Scaled engineering team from 30 to 120 headcount across software and data departments.
        - Streamlined candidate interview workflows reducing Time-to-Hire by 35%.

        EDUCATION
        B.A. in Human Resource Management - Northwestern University
        SHRM-CP Certified
        """
    },
    {
        "filename": "Healthcare_Dr_James_Wilson_Clinical_Specialist.pdf",
        "category": "Healthcare",
        "text": """
        DR. JAMES WILSON, MD
        Clinical Data Specialist & Healthcare Researcher
        james.wilson@email.com | (555) 918-2734 | Boston, MA

        SUMMARY
        Clinical Data Specialist with 7 years experience analyzing electronic health records (EHR), clinical trials data, HIPAA compliance, and biostatistics.

        SKILLS
        Healthcare: Clinical Data Management, EHR Systems (Epic, Cerner), HIPAA Compliance, Medical Terminology, Clinical Trials, Biostatistics

        EXPERIENCE
        Clinical Data Analyst | Metro General Hospital (2020 - Present)
        - Managed patient health data records ensuring strict HIPAA regulatory standards.
        - Analyzed oncology clinical trial protocols and patient outcome telemetry.

        EDUCATION
        Doctor of Medicine (MD) - Harvard Medical School
        M.S. in Health Informatics - Boston University
        """
    },
    {
        "filename": "Engineering_David_Kowalski_Mechanical_Lead.pdf",
        "category": "Engineering",
        "text": """
        DAVID KOWALSKI
        Senior Mechanical Engineer
        david.kowalski@email.com | (555) 629-4018 | Detroit, MI

        SUMMARY
        Mechanical Design Engineer with 8 years experience in CAD design, SolidWorks, finite element analysis (FEA), robotics, and manufacturing engineering.

        SKILLS
        Engineering: CAD, SolidWorks, AutoCAD, FEA, ANSYS, GD&T, Robotics, Thermal Analysis, Prototyping, Manufacturing

        EXPERIENCE
        Lead Mechanical Engineer | Automotive Dynamics Corp (2019 - Present)
        - Designed EV powertrain mechanical assemblies utilizing SolidWorks and FEA simulation.
        - Reduced component manufacturing defect rates by 22% through tolerance analysis.

        EDUCATION
        B.S. in Mechanical Engineering - University of Michigan
        Professional Engineer (PE) License
        """
    }
]

def generate_multi_domain_resumes(target_dir: str = "data/sample_resumes"):
    """Generate multi-category sample PDF resumes into data directory."""
    os.makedirs(target_dir, exist_ok=True)
    
    for item in MULTI_CATEGORY_RESUMES:
        file_path = os.path.join(target_dir, item["filename"])
        doc = pymupdf.open()
        page = doc.new_page()
        
        text = item["text"].strip()
        rect = pymupdf.Rect(50, 50, 550, 750)
        page.insert_textbox(rect, text, fontsize=10)
        
        doc.save(file_path)
        doc.close()
        print(f"Generated {item['category']} sample resume: {file_path}")

if __name__ == "__main__":
    generate_multi_domain_resumes()
