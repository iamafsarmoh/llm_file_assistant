"""
generate_sample_resumes.py - Creates 5-10 dummy resume files in TXT, PDF, and DOCX formats.
Run this script to set up sample data for testing.
"""

import os
from pathlib import Path

# Create directories
RESUME_DIR = "resumes"
os.makedirs(RESUME_DIR, exist_ok=True)

# Sample resume content templates
resumes_data = [
    {
        "name": "john_doe",
        "skills": ["Python", "Django", "PostgreSQL", "Docker"],
        "experience": "3 years as backend developer at TechCorp",
        "education": "BSc Computer Science, MIT"
    },
    {
        "name": "jane_smith",
        "skills": ["Java", "Spring Boot", "AWS", "Kubernetes"],
        "experience": "5 years as full-stack engineer at CloudSys",
        "education": "MSc Software Engineering, Stanford"
    },
    {
        "name": "alice_wong",
        "skills": ["Data Science", "Python", "Pandas", "TensorFlow"],
        "experience": "2 years as data analyst at DataViz Inc.",
        "education": "PhD Statistics, UC Berkeley"
    },
    {
        "name": "bob_martin",
        "skills": ["JavaScript", "React", "Node.js", "MongoDB"],
        "experience": "4 years as frontend lead at WebWorks",
        "education": "BSc Web Development, NYU"
    },
    {
        "name": "carol_white",
        "skills": ["DevOps", "CI/CD", "Terraform", "Prometheus"],
        "experience": "6 years as DevOps engineer at CloudOps",
        "education": "BEng Systems Engineering, Waterloo"
    },
    {
        "name": "david_kim",
        "skills": ["C++", "Embedded Systems", "RTOS", "ARM"],
        "experience": "8 years as firmware engineer at RoboTech",
        "education": "MSc Electrical Engineering, KAIST"
    },
    {
        "name": "emma_brown",
        "skills": ["UI/UX", "Figma", "Adobe XD", "HTML/CSS"],
        "experience": "3 years as product designer at DesignHub",
        "education": "BFA Interaction Design, RISD"
    }
]

def generate_txt_resume(resume, index):
    content = f"""RESUME: {resume['name'].replace('_', ' ').title()}
========================================
SKILLS: {', '.join(resume['skills'])}
EXPERIENCE: {resume['experience']}
EDUCATION: {resume['education']}
========================================
Additional Notes: Proficient in agile methodologies, strong problem-solving skills.
"""
    filepath = os.path.join(RESUME_DIR, f"resume_{resume['name']}.txt")
    with open(filepath, 'w') as f:
        f.write(content)
    print(f"✓ Created TXT: {filepath}")

def generate_docx_resume(resume, index):
    try:
        from docx import Document
        doc = Document()
        doc.add_heading(f"Resume: {resume['name'].replace('_', ' ').title()}", 0)
        doc.add_heading("Skills", level=1)
        doc.add_paragraph(', '.join(resume['skills']))
        doc.add_heading("Experience", level=1)
        doc.add_paragraph(resume['experience'])
        doc.add_heading("Education", level=1)
        doc.add_paragraph(resume['education'])
        filepath = os.path.join(RESUME_DIR, f"resume_{resume['name']}.docx")
        doc.save(filepath)
        print(f"✓ Created DOCX: {filepath}")
    except ImportError:
        print("⚠ python-docx not installed. Skipping DOCX generation.")

def generate_pdf_resume(resume, index):
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        title = f"Resume: {resume['name'].replace('_', ' ').title()}"
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt=title, ln=True)
        pdf.set_font("Arial", size=12)
        pdf.ln(10)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="Skills:", ln=True)
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, ', '.join(resume['skills']))
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="Experience:", ln=True)
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, resume['experience'])
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="Education:", ln=True)
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, resume['education'])
        filepath = os.path.join(RESUME_DIR, f"resume_{resume['name']}.pdf")
        pdf.output(filepath)
        print(f"✓ Created PDF: {filepath}")
    except ImportError:
        print("⚠ fpdf not installed. Skipping PDF generation.")

if __name__ == "__main__":
    print("Generating sample resume files...")
    for i, resume in enumerate(resumes_data[:10]):  # Generate up to 10
        generate_txt_resume(resume, i)
        generate_docx_resume(resume, i)
        generate_pdf_resume(resume, i)
    print(f"\n✅ Sample resumes generated in '{RESUME_DIR}/'")
    print("You can now run: python llm_file_assistant.py")