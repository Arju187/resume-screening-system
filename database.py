from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from pymongo import MongoClient

MYSql_Username = "root"
MYSql_Password = "G2tech%40123$%^"
MySQL_Host = "localhost"
Mysql_db = "resume_screening"

database_url = f"mysql+pymysql://{MYSql_Username}:{MYSql_Password}@{MySQL_Host}/{Mysql_db}"
engine = create_engine(database_url, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

mongo_client = MongoClient("mongodb://localhost:27017/")
mongo_db = mongo_client["resume_screening"]
skills_collection = mongo_db["resume_skills"]

def test_connections():

    try:
        with engine.connect():
            print("✅ MySQL Connected")

    except Exception as e:
        print("❌ MySQL Error")
        print(e)

    try:
        mongo_client.admin.command("ping")
        print("✅ MongoDB Connected")

    except Exception as e:
        print("❌ MongoDB Error")
        print(e)

if __name__ == "__main__":
    test_connections()