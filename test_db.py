from database import engine, skills_collection
from sqlalchemy import text

# Test MySQL
with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print("MySQL Connected:", result.scalar())

# Test MongoDB
print("MongoDB Connected:", skills_collection.name)