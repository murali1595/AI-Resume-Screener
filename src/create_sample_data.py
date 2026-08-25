"""
Generator script to populate sample PDF resumes for immediate 1-click testing.
Uses PyMuPDF to create valid PDF document files.
"""

import os
import pymupdf

SAMPLE_RESUMES = [
    {
        "filename": "Candidate_A_Alex_Rivera_Senior_Dev.pdf",
        "text": """
        ALEX RIVERA
        Senior Software Engineer
        alex.rivera@email.com | (555) 019-2831 | San Francisco, CA

        SUMMARY
        Senior Backend & Systems Engineer with 5+ years of software development experience specializing in Python, SQL, REST APIs, Microservices, Git, and Docker.

        SKILLS
        Languages: Python, SQL, JavaScript, HTML, CSS
        Frameworks: FastAPI, Django, Flask, Express
        Database & Tools: PostgreSQL, MySQL, Redis, Git, Docker, CI/CD, AWS
        Methodologies: Agile, System Design, REST API Architecture

        EXPERIENCE
        Senior Backend Engineer | TechCorp Inc.
        2023 - Present
        - Designed and deployed high-performance Python REST APIs handling 10M+ daily requests.
        - Managed PostgreSQL database schemas, indexing, and SQL queries for microservice backends.
        - Standardized Git branching strategies and Docker container deployment pipelines.

        Software Engineer | CloudScale Labs
        2021 - 2023
        - Built scalable Python microservices and integrated third-party REST API endpoints.
        - Automated CI/CD build scripts reducing deployment turnaround by 40%.

        EDUCATION
        B.Tech in Computer Science & Engineering
        University of California, Berkeley (2017 - 2021)
        """
    },
    {
        "filename": "Candidate_B_Priya_Sharma_Backend_Dev.pdf",
        "text": """
        PRIYA SHARMA
        Full Stack & Backend Developer
        priya.sharma@email.com | (555) 382-9102 | Austin, TX

        PROFESSIONAL SUMMARY
        Software developer with 3.5 years of experience in backend development using Python, Node.js, REST APIs, SQL, and Git. Passionate about performant cloud solutions.

        CORE COMPETENCIES
        - Programming: Python, JavaScript, TypeScript, SQL
        - Web Development: React, Node.js, Express, REST APIs
        - Infrastructure: Git, AWS, Docker, Linux, CI/CD
        - Databases: PostgreSQL, MongoDB

        WORK EXPERIENCE
        Software Developer | Apex Systems
        2022 - Present
        - Developed full-stack web features using React frontend and Node.js/Python backend.
        - Implemented RESTful APIs and connected relational SQL databases.
        - Version control and collaborative development using Git.

        Junior Developer | DataFlow Tech
        2021 - 2022
        - Written unit tests and Python scripts for data ingestion pipelines.

        EDUCATION
        Bachelor of Science in Computer Science
        University of Texas at Austin
        """
    },
    {
        "filename": "Candidate_C_Marcus_Vance_Data_Engineer.pdf",
        "text": """
        MARCUS VANCE
        Data Engineer & Python Specialist
        marcus.vance@email.com | (555) 741-0982 | Chicago, IL

        SUMMARY
        Data Engineer with 2 years of experience crafting ETL pipelines, writing optimized SQL queries, and building data services in Python and Pandas.

        SKILLS
        Languages: Python, SQL, Bash
        Data Stack: Pandas, NumPy, Spark, Snowflake, Airflow, PostgreSQL
        Tools: Git, Linux, Docker, AWS

        EXPERIENCE
        Data Engineer | Analytics Hub
        2022 - Present
        - Built automated Python ETL pipelines processing 500GB daily log telemetry.
        - Wrote complex PostgreSQL queries and data aggregation procedures.
        - Maintained code repositories using Git.

        EDUCATION
        Bachelor of Science in Information Technology
        Illinois Institute of Technology
        """
    },
    {
        "filename": "Candidate_D_David_Kim_Frontend_Engineer.pdf",
        "text": """
        DAVID KIM
        Frontend React Developer
        david.kim@email.com | (555) 492-1188 | Seattle, WA

        OBJECTIVE
        Frontend developer with 1.5 years experience building interactive web applications with React, TypeScript, HTML, and CSS.

        SKILLS
        - Frontend: React, TypeScript, JavaScript, HTML5, CSS3, Tailwind CSS, Redux
        - Version Control: Git, GitHub
        - Basic Backend Exposure: Node.js, REST APIs

        EXPERIENCE
        Frontend Developer | WebCraft Studios
        2023 - Present
        - Built responsive user interfaces with React and Tailwind CSS.
        - Integrated JSON REST API services with frontend web apps.

        EDUCATION
        Bachelor of Arts in Interactive Media
        University of Washington
        """
    },
    {
        "filename": "Candidate_E_Sarah_Jenkins_DevOps.pdf",
        "text": """
        SARAH JENKINS
        DevOps & Cloud Engineer
        sarah.jenkins@email.com | (555) 902-3341 | New York, NY

        SUMMARY
        DevOps Engineer with 4 years experience managing AWS cloud infrastructure, Kubernetes, Docker, Terraform, and CI/CD pipelines.

        SKILLS
        - Cloud & Infra: AWS, Kubernetes, Docker, Terraform, Ansible, Linux
        - Scripting: Python, Bash, Shell
        - CI/CD & Tools: Jenkins, Git, Prometheus, Grafana

        EXPERIENCE
        DevOps Engineer | CloudNative Systems
        2020 - Present
        - Automated AWS cloud provisioning using Terraform and Ansible.
        - Maintained Docker build setups and Kubernetes cluster deployments.
        - Managed Git release pipelines.

        EDUCATION
        B.S. in Computer Engineering
        Columbia University
        """
    }
]

def generate_sample_resumes(target_dir: str):
    """Generate sample PDF resume files into data directory."""
    os.makedirs(target_dir, exist_ok=True)
    
    for item in SAMPLE_RESUMES:
        file_path = os.path.join(target_dir, item["filename"])
        doc = pymupdf.open()
        page = doc.new_page()
        
        # Insert text into PDF
        text = item["text"].strip()
        rect = pymupdf.Rect(50, 50, 550, 750)
        page.insert_textbox(rect, text, fontsize=10)
        
        doc.save(file_path)
        doc.close()
        print(f"Generated sample resume: {file_path}")

if __name__ == "__main__":
    generate_sample_resumes("d:/AI-Resume-Screener/data/sample_resumes")
