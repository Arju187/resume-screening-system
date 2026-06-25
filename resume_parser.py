import pdfplumber

SKILLS = [
    "Python",
    "Java",
    "C++",
    "JavaScript",
    "React",
    "Node.js",
    "Django",
    "Flask",
    "SQL",
    "MySQL",
    "PostgreSQL",
    "MongoDB",
    "HTML",
    "CSS",
    "AWS",
    "Azure",
    "Docker",
    "Kubernetes",
    "Git",
    "Linux",
    "FastAPI"
    "machine learning",
    "data science",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "PyTorch",
    "OpenCV",
    "natural language processing",
    "c",
    "r",
    "react native",
    "angular",
    "vue.js",
    "swift",
    "kotlin",
    "ruby",
    "php",
    "laravel",
    "spring boot",
    "express.js",
    "graphql",
    "express",
    "rest api",
    "api development",
    "unit testing",
    "integration testing",
    "selenium",
    "junit",
    "pytest"
]
def extract_text(pdf_path):
    """
    Extract text from a PDF file.
    """
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
    return text

def extract_skills(text):
    """
    Extract matching skills from the resume text.
    """
    found_skills = []
    text = text.lower()
    for skill in SKILLS:
        if skill.lower() in text:
            found_skills.append(skill)
    return list(set(found_skills))  # Remove duplicates

def parse_resume(pdf_path):
    """
    Parse resume and return extracted data.
    """
    text = extract_text(pdf_path)
    skills = extract_skills(text)
    return{
        "text":text,
        "skills":skills
    }