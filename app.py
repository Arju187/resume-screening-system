from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy import text
from pymongo import MongoClient

app = FastAPI()
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])

MYSql_Username = "root"
MYSql_Password = "G2tech@123$%^"
MySQL_Host = "localhost"
Mysql_db = "resume_screening"

database_url = f"mysql+pymysql://{MYSql_Username}:{MYSql_Password}@{MySQL_Host}/{Mysql_db}"
engine = create_engine(database_url)

client = MongoClient("mongodb://localhost:27017/")
mongo_db = client["resume_screening"]
resume_collection = mongo_db["resumes"]

class Candidate(BaseModel):
    name: str
    email: str
    phone: str

class Job(BaseModel):
    title: str
    skills: str

class Resume(BaseModel):
    candidate_id: int
    skills: list[str]

@app.get("/")
def home():
    return {"message": "Welcome to the Resume Screening API"}

@app.post("/candidate")
def add_candidate(candidate: Candidate):
    query = text("""INSERT INTO candidates (name, email, phone) VALUES (:name, :email, :phone)""")
    with engine.begin() as conn:
        conn.execute(query,{"name": candidate.name, "email": candidate.email, "phone": candidate.phone})
        return {"message": "Candidate added successfully"}
    
@app.get("/candidates")
def get_candidates():
    query = text("""Select * from candidates""")
    with engine.begin() as conn:
        result = conn.execute(query)
        data = []
        for row in result:
            data.append({"id": row.id, "name":row.name, "email": row.email, "phone":row.phone})
    return {"candidates": data}

@app.delete("/candidate/{candidate_id}")
def delete_candidate(candidate_id: int):
    query = text("""DELETE FROM candidates WHERE id = :id""")
    with engine.begin() as conn:
        conn.execute(query, {"id": candidate_id})
        return {"message": "Candidate deleted successfully"}
    
@app.post("/job")
def add_job(job: Job):
    query = text("""insert into jobs(title,skills) values (:title,:skills)""")
    with engine.begin() as conn:
        conn.execute(query, {"title": job.title, "skills": job.skills})
        return {"message": "Job added successfully"}
    
@app.get("/jobs")
def get_jobs():
    query = text("select * from jobs")
    with engine.connect() as conn:
        result =conn.execute(query)
        jobs = []
        for row in result:
            jobs.append({"id": row.id,"title": row.title,"skills":row.skills})
            return {"jobs": jobs}
        
@app.delete("/job/{job_id}")
def delete_job(job_id: int):
    query = text("""delete from jobs where id = :id""")
    with engine.begin() as conn:
        conn.execute(query, {"id": job_id})
        return {"message": "Job deleted successfully"}
    
@app.post("/resume")
def add_resume(resume: Resume):
    resume_collection.insert_one({"candidate_id": resume.candidate_id, "skills": resume.skills})
    return{"message": "Resume added & stored successfully"}

@app.get("/search/{skill}")
def search_skill(skill:str):
    data = []
    resumes = resume_collection.find({"skills":skill.lower()})
    for item in resumes:
        candidate_query = text("""select * from candidates where id = :id""")
        with engine.connect() as conn:
            candidate = conn.execute(candidate_query, {"id": item["candidate_id"]}).fetchone()
            if candidate:
                data.append({"id": candidate.id, "name": candidate.name, "email": candidate.email, "skills": item["skills"]})
    return {"candidates": data}

@app.get("/recommendations/{job_id}")
def recommend(job_id: int):
    query = text("""select * from jobs where id=:id""")
    with engine.connect() as conn:
        job = conn.execute(query,{"id": job_id}).fetchone()
        if not job:
            return []
        job_skills = [skill.strip().lower() for skill in job.skills.split(",")]
        recommendations = []
        resumes = resume_collection.find()
        for resume in resumes:
            candidate_skills = [skill.lower() for skill in resume["skills"]]
            matched = len(set(job_skills) & set(candidate_skills))
            score = round(matched/len(job_skills)*100, 2)
            candidate_query = text("""select * from candidates where id = :id""")
            with engine.connect() as conn:
                candidate = conn.execute(candidate_query, {"id": resume["candidate_id"]}).fetchone()
                if candidate:
                    recommendations.append({ "name": candidate.name, "score": score , "skills": candidate_skills})

        recommendations.sort(key=lambda x : x["score"],reverse=True)
        return {"recommendations": recommendations}