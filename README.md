# AI Resume Screening System
## Features
- Candidate Management
  - Add Candidate
  - View Candidate
  - Update Candidate
  - Delete Candidate

- Job Management
  - Add Job
  - View Job
  - Update Job
  - Delete Job

- Resume Upload
  - Upload PDF Resume
  - Store Resume in Uploads Folder
  - View Uploaded Resume

- Resume Parsing
  - Extract Email
  - Extract Phone Number
  - Extract Skills
  - Extract Experience

- MongoDB Integration
  - Store Extracted Skills
  - Search Candidates by Skill

- Dashboard
  - Total Candidates
  - Total Jobs
  - Uploaded Resumes
  - Parsed Resumes

- Responsive User Interface

## Technologies Used
### Backend
- Python
- FastAPI
- SQLAlchemy
- PyMySQL
- pdfplumber
### Frontend
- HTML
- CSS
- JavaScript
### Database
- MySQL
- MongoDB
---
### Create Virtual Environment
Windows
```bash
python -m venv venv
```
Activate
```bash
venv\Scripts\activate
```
---
### Install Dependencies
```bash
pip install -r requirements.txt
```
---
## Configure MySQL
Create database
```sql
CREATE DATABASE resume_screening;
USE resume_screening;
CREATE TABLE candidates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    education VARCHAR(100),
    experience INT DEFAULT 0,
    resume_file VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_title VARCHAR(100) NOT NULL,
    company VARCHAR(100) NOT NULL,
    required_skills TEXT NOT NULL,
    required_experience INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
``` 
---
## Configure MongoDB
Start MongoDB service.
Default connection:
```
mongodb://localhost:27017
```
Database
```
resume_screening
```
Collection
```
skills
```
---
## Run Project
```bash
python app.py
```
or
```bash
uvicorn app:app --reload
```
Open Browser
```
http://127.0.0.1:8000
```
Swagger API
```
http://127.0.0.1:8000/docs
```
---
## END THE PROGRAM
