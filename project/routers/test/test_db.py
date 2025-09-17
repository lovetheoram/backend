from project.database import SessionLocal
from project import models

db = SessionLocal()

try:
    result = db.query(models.User).all()
    print("DB connected. Users:", result)
except Exception as e:
    print("DB connection error:", e)
finally:
    db.close()
