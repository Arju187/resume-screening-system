import re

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
    "FastAPI",
    "machine learning",
    "data science",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "PyTorch",
    "OpenCV",
    "natural language processing",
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
    "unit testing",
    "integration testing",
    "selenium",
    "junit",
    "pytest",
    "REST API"
]
def extract_text(pdf_path):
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

def extract_name(text):

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    ignore_words = {
        "WORK EXPERIENCE",
        "EDUCATION",
        "SKILLS",
        "PROJECTS",
        "SUMMARY",
        "CERTIFICATIONS"
    }

    name = []

    for line in lines[:10]:

        # Stop if email appears
        if "@" in line:
            break

        # Skip headings
        if line.upper() in ignore_words:
            continue

        # Skip lines containing numbers
        if any(char.isdigit() for char in line):
            continue

        words = line.split()

        # Keep only lines that look like names
        if len(words) <= 2 and all(word.isalpha() for word in words):

            name.extend(words)

            if len(name) >= 2:
                break

    if len(name) >= 2:
        return " ".join(name[:2])

    elif len(name) == 1:
        return name[0]

    return "Unknown"

def extract_skills(text):

    found_skills = []

    text = text.lower()

    for skill in SKILLS:

        # Match complete words only
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"

        if re.search(pattern, text):
            found_skills.append(skill)

    return sorted(list(set(found_skills)))  

def extract_email(text):
    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    match = re.search(pattern, text)
    if match:
        return match.group()
    return ""

def extract_phone(text):

    pattern = r"(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})"

    match = re.search(pattern, text)

    if match:
        return match.group().strip()

    return ""

def extract_experience(text):

    pattern = r"(\d+)\+?\s*(years|year)"

    match = re.search(pattern, text.lower())

    if match:

        return int(match.group(1))

    return 0

def parse_resume(pdf_path):
    text = extract_text(pdf_path)

    skills = extract_skills(text)
    email = extract_email(text)
    phone = extract_phone(text)
    experience = extract_experience(text)
    return{
        "skills":skills,
        "email":email,
        "phone":phone,
        "experience":experience
    }

if __name__ == "__main__":

    data = parse_resume("uploads/python-developer.pdf")

    print(data)