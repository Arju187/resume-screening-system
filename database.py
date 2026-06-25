from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from pymongo import MongoClient

MYSql_Username = "root"
MYSql_Password = "G2tech@123$%^"
MySQL_Host = "localhost"
Mysql_db = "resumescreening"

database_url = f"mysql+pymysql://{MYSql_Username}:{MYSql_Password}@{MySQL_Host}/{Mysql_db}"
engine = create_engine(database_url)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

mongo_client = MongoClient("mongodb://localhost:27017/")
mongo_db = mongo_client["resume_screening"]
skills_collection = mongo_db["resume_skills"]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:   
        db.close()