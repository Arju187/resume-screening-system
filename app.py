from fastapi import FastAPI, Request
from fastapi import Form, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from database import engine, skills_collection
from resume_parser import parse_resume
import os
import shutil
import uvicorn
app = FastAPI(
    title="AI Resume Screening System"
)
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)
templates = Jinja2Templates(
    directory="templates"
)
UPLOAD_FOLDER = "uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )
@app.get("/dashboard")
def dashboard():
    with engine.connect() as conn:
        total_candidates = conn.execute(
            text("SELECT COUNT(*) FROM candidates")
        ).scalar()
        total_jobs = conn.execute(
            text("SELECT COUNT(*) FROM jobs")
        ).scalar()
        uploaded_resumes = conn.execute(
            text("""
            SELECT COUNT(*)
            FROM candidates
            WHERE resume_file IS NOT NULL
            """)
        ).scalar()
    parsed_resumes = skills_collection.count_documents({})
    return {
        "total_candidates": total_candidates,
        "total_jobs": total_jobs,
        "uploaded_resumes": uploaded_resumes,
        "parsed_resumes": parsed_resumes
    }
@app.get("/health")
def health():
    return {
        "status": "Running",
        "application": "AI Resume Screening System"
    }
@app.post("/candidate")
def add_candidate(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    education: str = Form(...),
    experience: int = Form(...)
):
    if name.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Name is required"
        )
    with engine.begin() as conn:
        existing = conn.execute(
            text("""
                SELECT id
                FROM candidates
                WHERE email=:email
            """),
            {
                "email": email
            }
        ).fetchone()
        if existing:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )
        conn.execute(
            text("""INSERT INTO candidates(name,email,phone,education,experience)VALUES(:name,:email,:phone,:education,:experience)"""),{"name": name,"email": email,"phone": phone,"education": education,"experience": experience}
        )
    return {
        "message": "Candidate added successfully"
    }
@app.get("/candidates")
def get_candidates():
    with engine.connect() as conn:
        result = conn.execute(
            text("""SELECT * FROM candidates ORDER BY id DESC""")
        )
        candidates = []
        for row in result:
            candidates.append(
                dict(row._mapping)
            )
    return candidates
@app.put("/candidate/{candidate_id}")
def update_candidate(
    candidate_id: int,
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    education: str = Form(...),
    experience: int = Form(...)
):
    with engine.begin() as conn:
        candidate = conn.execute(
            text("""SELECT * FROM candidates WHERE id=:id"""),{"id": candidate_id}).fetchone()
        if candidate is None:
            raise HTTPException(
                status_code=404,
                detail="Candidate not found"
            )
        conn.execute(text("""UPDATE candidates SET name=:name,email=:email,phone=:phone,education=:education,experience=:experience WHERE id=:id"""),{"id": candidate_id,"name": name,"email": email,"phone": phone,"education": education,"experience": experience})
    return {
        "message": "Candidate updated successfully"
    }
@app.delete("/candidate/{candidate_id}")
def delete_candidate(candidate_id: int):
    with engine.begin() as conn:
        candidate = conn.execute(
            text("""SELECT * FROM candidates WHERE id=:id"""),{"id": candidate_id}).fetchone()
        if candidate is None:
            raise HTTPException(
                status_code=404,
                detail="Candidate not found"
            )
        conn.execute(text("""DELETE FROM candidates WHERE id=:id"""),{"id": candidate_id})
    skills_collection.delete_many({"candidate_id": candidate_id})
    return {
        "message": "Candidate deleted successfully"
    }
@app.post("/job")
def add_job(
    job_title: str = Form(...),
    company: str = Form(...),
    required_skills: str = Form(...),
    required_experience: int = Form(...)
):
    with engine.begin() as conn:
        existing = conn.execute(text("""SELECT id FROM jobs WHERE job_title=:job_title AND company=:company"""),{"job_title": job_title,"company": company}).fetchone()
        if existing:
            raise HTTPException(
                status_code=400,
                detail="Job already exists"
            )
        conn.execute(text("""INSERT INTO jobs(job_title, company, required_skills, required_experience)VALUES(:job_title, :company, :required_skills, :required_experience)"""),{"job_title": job_title,"company": company,"required_skills": required_skills,"required_experience": required_experience})    
@app.get("/jobs")
def get_jobs():
    with engine.connect() as conn:
        result = conn.execute(text("""SELECT * FROM jobs ORDER BY id DESC"""))
        jobs = []
        for row in result:
            jobs.append(
                dict(row._mapping)
            )
    return jobs
@app.put("/job/{job_id}")
def update_job(
    job_id: int,
    job_title: str = Form(...),
    company: str = Form(...),
    required_skills: str = Form(...),
    required_experience: int = Form(...)
):
    with engine.begin() as conn:
        job = conn.execute(text("""SELECT * FROM jobs WHERE id=:id"""),{"id": job_id}).fetchone()
        if job is None:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )
        conn.execute(text("""UPDATE jobs SET job_title=:job_title,company=:company,required_skills=:required_skills,required_experience=:required_experience WHERE id=:id"""),{"id": job_id,"job_title": job_title,"company": company,"required_skills": required_skills,"required_experience": required_experience})
    return {
        "message": "Job updated successfully"
    }
@app.delete("/job/{job_id}")
def delete_job(job_id: int):
    with engine.begin() as conn:
        job = conn.execute(text("""SELECT * FROM jobs WHERE id=:id"""),{"id": job_id}).fetchone()
        if job is None:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )
        conn.execute(text("""DELETE FROM jobs WHERE id=:id"""),{"id": job_id})
    return {
        "message": "Job deleted successfully"
    }
@app.post("/upload")
def upload_resume(
    candidate_id: int = Form(...),
    resume: UploadFile = File(...)
):
    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )
    with engine.begin() as conn:
        candidate = conn.execute(text("""SELECT * FROM candidates WHERE id=:id"""),{"id": candidate_id}).fetchone()
        if candidate is None:
            raise HTTPException(
                status_code=404,
                detail="Candidate not found"
            )
    filename = f"{candidate_id}_{resume.filename}"

    file_path = os.path.join(
        UPLOAD_FOLDER,
        filename
    )
    with open(file_path, "wb") as file:
        shutil.copyfileobj(
            resume.file,
            file
        )
    resume_data = parse_resume(file_path)
    skills_collection.delete_many({"candidate_id": candidate_id})
    skills_collection.insert_one({"candidate_id": candidate_id,"skills": resume_data["skills"]})
    with engine.begin() as conn:
        conn.execute(text("""UPDATE candidates SET resume_file=:resume WHERE id=:id"""),{"resume": filename,"id": candidate_id})
    return {
        "message": "Resume uploaded successfully",
        "email": resume_data["email"],
        "phone": resume_data["phone"],
        "skills": resume_data["skills"],
        "experience": resume_data["experience"]
    }
@app.get("/search/{skill}")
def search_candidate(skill: str):
    results = skills_collection.find({
        "skills": {
            "$regex": f"^{skill}$",
            "$options": "i"
        }
    })
    candidates = []
    with engine.connect() as conn:
        for item in results:
            candidate = conn.execute(text("""SELECT * FROM candidates WHERE id=:id"""),{"id": item["candidate_id"]}).fetchone()
            if candidate:
                data = dict(candidate._mapping)
                data["skills"] = item["skills"]
                candidates.append(data)
    return candidates
@app.get("/recommend/{candidate_id}")
def recommend(candidate_id: int):
    resume = skills_collection.find_one({"candidate_id": candidate_id})
    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not uploaded"
        )
    candidate_skills = [
        skill.lower()
        for skill in resume["skills"]
    ]
    recommendations = []
    with engine.connect() as conn:
        jobs = conn.execute(text("SELECT * FROM jobs")).fetchall()
        for job in jobs:
            job = dict(job._mapping)
            required = [
                skill.strip().lower()
                for skill in job["required_skills"].split(",")
            ]
            matched = list(
                set(candidate_skills) &
                set(required)
            )
            score = 0
            if len(required) > 0:
                score = round(len(matched) / len(required) * 100)
            if score >= 80:
                priority = "High"
            elif score >= 50:
                priority = "Medium"
            else:
                priority = "Low"
            missing = []
            for skill in required:
                if skill not in matched:
                    missing.append(skill)
            recommendations.append({
                "job_title": job["job_title"],
                "company": job["company"],
                "required_skills": required,
                "matched_skills": matched,
                "missing_skills": missing,
                "match_score": score,
                "priority": priority
            })
    recommendations.sort(
        key=lambda x: x["match_score"],
        reverse=True
    )
    return recommendations
if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )