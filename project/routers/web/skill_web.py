from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from project.database import get_db
from project import models
from fastapi.templating import Jinja2Templates

templates=Jinja2Templates(directory="project/templates")



router = APIRouter(tags=["Skill Web"])

@router.get("/admin/skills")
def skill_page(request: Request, db: Session = Depends(get_db)):
    skills = db.query(models.Skill).all()
    return templates.TemplateResponse("admin_skills.html", {"request": request, "skills": skills})


@router.post("/admin/skills/add")
def add_skill(request: Request, skill_name: str = Form(...), db: Session = Depends(get_db)):
    new_skill = models.Skill(name=skill_name)
    db.add(new_skill)
    db.commit()
    return RedirectResponse("/admin/skills", status_code=303)

@router.get("/admin/skills/delete/{skill_id}")
def delete_skill(skill_id: int, db: Session = Depends(get_db)):
    skill = db.query(models.Skill).filter_by(id=skill_id).first()
    if skill:
        db.delete(skill)
        db.commit()
    return RedirectResponse("/admin/skills", status_code=303)