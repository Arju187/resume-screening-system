from fastapi import FastAPI,UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from sqlalchemy import text

import os
import shutil
from database import skills_collection, engine
from resume_parser import parse_resume
import uvicorn

app = FastAPI(title="Resume Screening System")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
UPLOAD_FOLDER = "uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/candidate")
def add_candidate(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    experience: int = Form(...),
    education: str = Form(...)
):

    if not name.strip():
        raise HTTPException(status_code=400, detail="Name is required")

    with engine.begin() as conn:

        # Check duplicate email
        existing = conn.execute(
            text("SELECT * FROM candidates WHERE email=:email"),
            {"email": email}
        ).fetchone()

        if existing:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

        # Insert candidate
        conn.execute(
            text("""
            INSERT INTO candidates
            (name,email,phone,experience,education)
            VALUES
            (:name,:email,:phone,:experience,:education)
            """),
            {
                "name": name,
                "email": email,
                "phone": phone,
                "experience": experience,
                "education": education
            }
        )

    return {"message": "Candidate added successfully"}


@app.get("/candidates")
def get_candidates():
    with engine.connect() as conn:
        result = conn.execute(text("Select * from candidates"))
        candidates = []
        for row in result:
            candidates.append(dict(row._mapping))
    return candidates


@app.put("/candidate/{candidate_id}")
def update_candidate(candidate_id:int,name:str=Form(...),email:str=Form(...),phone:str=Form(...),experience:int=Form(...),education:str=Form(...)):
    with engine.begin() as conn:
        result = conn.execute(text("Select * from candidates where id = :id"),{"id": candidate_id}).fetchone()
        if result is None:
            raise HTTPException(status_code=404, detail="Candidate not found")
        conn.execute(text("""Update candidates set name=:name,email=:email,phone=:phone,experience=:experience,education=:education where id=:id"""),{"id":candidate_id,"name": name, "email": email, "phone": phone, "experience": experience, "education": education})
    return {"message": "Candidate updated successfully"}


@app.delete("/candidate/{candidate_id}")
def delete_candidate(candidate_id:int):
    with engine.begin() as conn:
        result = conn.execute(text("select * from candidates where id = :id"),{"id": candidate_id}).fetchone()
        if result is None:
            raise HTTPException(status_code=404, detail="Candidate not found")
        conn.execute(text("Delete from candidates where id = :id"),{"id": candidate_id})
    return{"message": "Candidate deleted successfully"}

@app.post("/job")
def add_job(
    title: str = Form(...),
    description: str = Form(...),
    skills: str = Form(...)
):

    # Validation
    if not title.strip():
        raise HTTPException(
            status_code=400,
            detail="Job title is required"
        )

    with engine.begin() as conn:

        conn.execute(
            text("""
            INSERT INTO jobs
            (title,description,skills)
            VALUES
            (:title,:description,:skills)
            """),
            {
                "title": title,
                "description": description,
                "skills": skills
            }
        )

    return {"message": "Job added successfully"}

@app.get("/jobs")
def get_jobs():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM jobs"))
        jobs = []
        for row in result:
            jobs.append(dict(row._mapping))
    return jobs

@app.put("/job/{job_id}")
def update_job(job_id:int,title:str=Form(...),description:str=Form(...),skills:str=Form(...)):
    with engine.begin() as conn:
        result = conn.execute(text("select * from jobs where id = :id"),{"id":job_id}).fetchone()
        if result is None:
            raise HTTPException(status_code=404, detail="Job not found")
        conn.execute(text("""Update jobs set title=:title,description=:description,skills=:skills where id=:id"""),{"id":job_id,"title": title, "description": description, "skills": skills})
    return {"message": "Job updated successfully"}

@app.delete("/job/{job_id}")
def delete_job(job_id:int):
    with engine.begin() as conn:
        result = conn.execute(text("select * from jobs where id = :id"),{"id":job_id}).fetchone()
        if result is None:
            raise HTTPException(status_code=404, detail="Job not found")
        conn.execute(text("Delete from jobs where id = :id"),{"id":job_id})
    return {"message": "Job deleted successfully"}

@app.post("/upload")
def upload_resume(
    candidate_id: int = Form(...),
    resume: UploadFile = File(...)
):

    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    with engine.begin() as conn:

        candidate = conn.execute(
            text("SELECT * FROM candidates WHERE id=:id"),
            {"id": candidate_id}
        ).fetchone()

        if candidate is None:
            raise HTTPException(
                status_code=404,
                detail="Candidate not found"
            )

    # Save file
    file_path = os.path.join(UPLOAD_FOLDER, resume.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resume.file, buffer)

    # Parse resume
    data = parse_resume(file_path)
    skills = data["skills"]

    # Save skills to MongoDB
    skills_collection.delete_many({"candidate_id": candidate_id})

    skills_collection.insert_one({
        "candidate_id": candidate_id,
        "skills": skills
    })

    # Update MySQL
    with engine.begin() as conn:

        conn.execute(
            text("UPDATE candidates SET resume=:resume WHERE id=:id"),
            {
                "resume": resume.filename,
                "id": candidate_id
            }
        )

    return {
        "message": "Resume uploaded successfully",
        "skills": skills
    }

@app.get("/search/{skill}")
def search_candidates(skill:str):
    results = skills_collection.find({"skills": {"$regex": f"^{skill}$","$options": "i"}})
    candidates = []
    with engine.connect() as conn:
        for item in results:
            candidate = conn.execute(text("select * from candidates where id = :id"),{"id": item["candidate_id"]}).fetchone()
            if candidate:
                data = dict(candidate._mapping)
                data["skills"] = item["skills"]
                candidates.append(data)
    return candidates

@app.get("/recommend/{job_id}")
def recommend_candidates(job_id:int):
    with engine.connect() as conn:
        job = conn.execute(text("select * from jobs where id = :id"),{"id": job_id}).fetchone()
        if job is None:
            raise HTTPException(status_code=404, detail="Job not found")
        job = dict(job._mapping)
    required_skills = [
    skill.strip().lower()
    for skill in job["skills"].split(",")
    ]
    recommendations = []
    
    for item in skills_collection.find():
        candidate_skills = [
            skill.lower()
            for skill in item["skills"]
        ]
        common = len(set(required_skills)&set(candidate_skills))
        score = round(common/len(required_skills)*100) if required_skills else 0
        with engine.connect() as conn:
            candidate = conn.execute(text("select * from candidates where id = :id"),{"id": item["candidate_id"]}).fetchone()
            if candidate:
                data = dict(candidate._mapping)
                data["skills"] = candidate_skills
                data["match_percentage"] = score
                data["matched_skills"] = common
                recommendations.append(data)
    recommendations.sort(key=lambda x: x["match_percentage"], reverse=True)
    return recommendations

@app.get("/dashboard")
def dashboard():
    with engine.connect() as conn:
        candidate_count = conn.execute(text("select count(*) from candidates")).scalar()
        job_count = conn.execute(text("select count(*) from jobs")).scalar()
        uploaded = conn.execute(text("select count(*) from candidates where resume is not null")).scalar()

    return{"total_candidates": candidate_count, "total_jobs": job_count, "resumes_uploaded": uploaded}

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000,reload=True)
