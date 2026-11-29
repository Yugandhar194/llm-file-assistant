"""Creates the dummy resumes in ./resumes (3 PDF, 3 TXT, 2 DOCX). Run once."""

from pathlib import Path

from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

OUT = Path("resumes")

RESUMES = [
    {
        "file": "resume_john_doe.pdf",
        "name": "John Doe",
        "title": "Backend Developer",
        "email": "john.doe@example.com",
        "summary": "Backend developer with 5 years of Python experience building REST APIs and data pipelines.",
        "skills": "Python, Django, Flask, PostgreSQL, Docker, AWS, Redis",
        "experience": [
            ("Senior Backend Developer, Nimbus Cloud (2022-Present)",
             "Built Python microservices handling 2M requests per day. Cut API latency by 35% with Redis caching."),
            ("Software Developer, DataBridge (2019-2022)",
             "Wrote Python ETL pipelines and Django REST services for a logistics platform."),
        ],
        "education": "B.S. Computer Science, University of Texas at Austin, 2019",
    },
    {
        "file": "resume_priya_sharma.pdf",
        "name": "Priya Sharma",
        "title": "Machine Learning Engineer",
        "email": "priya.sharma@example.com",
        "summary": "ML engineer with 4 years of Python experience training and deploying NLP models.",
        "skills": "Python, PyTorch, scikit-learn, Pandas, SQL, MLflow, Kubernetes",
        "experience": [
            ("ML Engineer, Lexica AI (2022-Present)",
             "Fine-tuned transformer models for document classification in Python. Deployed models on Kubernetes."),
            ("Data Analyst, RetailWorks (2020-2022)",
             "Built Python dashboards and churn models that improved retention by 12%."),
        ],
        "education": "M.S. Data Science, IIT Bombay, 2020",
    },
    {
        "file": "resume_carlos_mendez.pdf",
        "name": "Carlos Mendez",
        "title": "Frontend Developer",
        "email": "carlos.mendez@example.com",
        "summary": "Frontend developer focused on accessible, fast web apps built with React and TypeScript.",
        "skills": "JavaScript, TypeScript, React, Next.js, CSS, Jest, Figma",
        "experience": [
            ("Frontend Developer, Pixelcraft (2021-Present)",
             "Led a React and TypeScript rewrite of the customer dashboard. Improved Lighthouse score from 62 to 94."),
            ("Junior Web Developer, Studio North (2019-2021)",
             "Built marketing sites and landing pages with HTML, CSS and JavaScript."),
        ],
        "education": "B.A. Interactive Media, University of Miami, 2019",
    },
    {
        "file": "resume_emily_chen.txt",
        "name": "Emily Chen",
        "title": "Full Stack Developer",
        "email": "emily.chen@example.com",
        "summary": "Full stack developer with 3 years of experience in Python and JavaScript.",
        "skills": "Python, FastAPI, React, MongoDB, Git, Docker",
        "experience": [
            ("Full Stack Developer, Brightside (2022-Present)",
             "Built FastAPI services in Python and React front ends for a healthcare scheduling product."),
            ("Intern, CloudNine (2021)",
             "Automated report generation with Python scripts."),
        ],
        "education": "B.S. Information Systems, University of Washington, 2022",
    },
    {
        "file": "resume_rahul_verma.txt",
        "name": "Rahul Verma",
        "title": "Java Backend Engineer",
        "email": "rahul.verma@example.com",
        "summary": "Backend engineer with 6 years of experience designing Java and Spring Boot services.",
        "skills": "Java, Spring Boot, Hibernate, MySQL, Kafka, JUnit, Maven",
        "experience": [
            ("Senior Java Engineer, FinEdge (2020-Present)",
             "Designed payment microservices in Spring Boot processing 500K transactions daily."),
            ("Java Developer, Infosys (2017-2020)",
             "Maintained banking back-end modules and wrote JUnit test suites."),
        ],
        "education": "B.Tech Computer Engineering, Pune University, 2017",
    },
    {
        "file": "resume_sara_johnson.txt",
        "name": "Sara Johnson",
        "title": "Data Analyst",
        "email": "sara.johnson@example.com",
        "summary": "Data analyst who turns messy business data into clear reports. Some Python scripting for automation.",
        "skills": "SQL, Excel, Tableau, Power BI, basic Python",
        "experience": [
            ("Data Analyst, Harbor Insurance (2021-Present)",
             "Built Tableau dashboards for claims analysis. Used Python scripts to automate weekly reporting."),
            ("Business Analyst, Greenleaf (2019-2021)",
             "Wrote SQL queries and Excel models for sales forecasting."),
        ],
        "education": "B.B.A. Business Analytics, University of Illinois, 2019",
    },
    {
        "file": "resume_michael_brown.docx",
        "name": "Michael Brown",
        "title": "DevOps Engineer",
        "email": "michael.brown@example.com",
        "summary": "DevOps engineer with 7 years of experience automating cloud infrastructure and CI/CD.",
        "skills": "AWS, Terraform, Jenkins, Docker, Kubernetes, Bash, Go",
        "experience": [
            ("Senior DevOps Engineer, Stackline (2020-Present)",
             "Moved 40 services to Kubernetes and cut deployment time from 45 to 8 minutes using Terraform and Jenkins."),
            ("Systems Engineer, Ironclad Hosting (2016-2020)",
             "Managed Linux servers and wrote Bash tooling for monitoring."),
        ],
        "education": "B.S. Information Technology, Georgia Tech, 2016",
    },
    {
        "file": "resume_aisha_khan.docx",
        "name": "Aisha Khan",
        "title": "Data Engineer",
        "email": "aisha.khan@example.com",
        "summary": "Data engineer with 5 years of Python experience building large-scale batch and streaming pipelines.",
        "skills": "Python, Spark, Airflow, Kafka, Snowflake, dbt, SQL",
        "experience": [
            ("Data Engineer, Orbit Analytics (2021-Present)",
             "Built Airflow DAGs and PySpark jobs in Python that process 3 TB of data per day."),
            ("Software Engineer, Quantica (2019-2021)",
             "Developed Python data validation tools and Kafka consumers."),
        ],
        "education": "B.S. Mathematics and Computer Science, University of Toronto, 2019",
    },
]


def as_text(r):
    lines = [r["name"], r["title"], r["email"], "", "SUMMARY", r["summary"], "",
             "SKILLS", r["skills"], "", "EXPERIENCE"]
    for role, detail in r["experience"]:
        lines += [role, "- " + detail, ""]
    lines += ["EDUCATION", r["education"], ""]
    return "\n".join(lines)


def write_txt(r, path):
    path.write_text(as_text(r), encoding="utf-8")


def write_pdf(r, path):
    styles = getSampleStyleSheet()
    story = [Paragraph(r["name"], styles["Title"]),
             Paragraph(f'{r["title"]} | {r["email"]}', styles["Normal"]),
             Spacer(1, 12)]
    sections = [("Summary", r["summary"]), ("Skills", r["skills"])]
    for heading, body in sections:
        story += [Paragraph(heading, styles["Heading2"]), Paragraph(body, styles["Normal"])]
    story.append(Paragraph("Experience", styles["Heading2"]))
    for role, detail in r["experience"]:
        story += [Paragraph(f"<b>{role}</b>", styles["Normal"]), Paragraph(detail, styles["Normal"]), Spacer(1, 6)]
    story += [Paragraph("Education", styles["Heading2"]), Paragraph(r["education"], styles["Normal"])]
    SimpleDocTemplate(str(path), pagesize=letter, title=r["name"], author=r["name"]).build(story)


def write_docx(r, path):
    doc = Document()
    doc.add_heading(r["name"], 0)
    doc.add_paragraph(f'{r["title"]} | {r["email"]}')
    doc.add_heading("Summary", 2)
    doc.add_paragraph(r["summary"])
    doc.add_heading("Skills", 2)
    doc.add_paragraph(r["skills"])
    doc.add_heading("Experience", 2)
    for role, detail in r["experience"]:
        doc.add_paragraph().add_run(role).bold = True
        doc.add_paragraph(detail)
    doc.add_heading("Education", 2)
    doc.add_paragraph(r["education"])
    doc.save(str(path))


WRITERS = {".txt": write_txt, ".pdf": write_pdf, ".docx": write_docx}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for resume in RESUMES:
        path = OUT / resume["file"]
        WRITERS[path.suffix](resume, path)
        print("created", path)
