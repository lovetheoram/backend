from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from project.database import get_db
from project import models
from fastapi.templating import Jinja2Templates
from typing import List

templates = Jinja2Templates(directory="project/templates")
router = APIRouter(tags=["Requirements"])


# ------------------- Helper -------------------
def get_attr(obj, attr_name):
    """Safely get an attribute from an object. Returns '' if missing or None"""
    return getattr(obj, attr_name, '') or ''


# ------------------- Create requirement form -------------------
@router.get("/requirement")
def requirement_form(request: Request, db: Session = Depends(get_db)):
    skills = db.query(models.Skill).all()
    return templates.TemplateResponse(
        "project_form.html",
        {"request": request, "skills": skills}
    )


# ------------------- Create requirement submit -------------------
@router.post("/requirement")
def add_requirement(
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    l1_skills: List[str] = Form([]),
    l2_skills: List[str] = Form([]),
    l3_skills: List[str] = Form([]),
    soft_skills: List[str] = Form([]),
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    requirement = models.Requirement(
        user_id=user_id,
        title=title,
        description=description,
        l1_skills=",".join(l1_skills),
        l2_skills=",".join(l2_skills),
        l3_skills=",".join(l3_skills),
        soft_skills=",".join(soft_skills)
    )
    db.add(requirement)
    db.commit()
    return RedirectResponse("/requirements", status_code=303)


# ------------------- List all requirements -------------------
@router.get("/requirements")
def list_requirements(request: Request, db: Session = Depends(get_db)):
    requirements = db.query(models.Requirement).all()
    return templates.TemplateResponse(
        "requirements_list.html",
        {"request": request, "requirements": requirements}
    )


# ------------------- View single requirement -------------------
@router.get("/requirement/{req_id}")
def view_requirement(req_id: int, request: Request, db: Session = Depends(get_db)):
    requirement = db.query(models.Requirement).filter(models.Requirement.id == req_id).first()
    if not requirement:
        return RedirectResponse("/requirements", status_code=303)

    # Fetch all skills once
    all_skills = {str(skill.id): skill.name for skill in db.query(models.Skill).all()}

    # Helper function: CSV of IDs → readable names
    def ids_to_names(csv_ids):
        if not csv_ids:
            return ""
        return ", ".join(all_skills.get(i.strip(), "") for i in csv_ids.split(",") if i.strip())

    # Map requirement skill IDs to names
    l1_names = ids_to_names(requirement.l1_skills)
    l2_names = ids_to_names(requirement.l2_skills)
    l3_names = ids_to_names(requirement.l3_skills)
    soft_names = ids_to_names(requirement.soft_skills)

    return templates.TemplateResponse(
        "requirement_detail.html",
        {
            "request": request,
            "requirement": requirement,
            "l1_names": l1_names,
            "l2_names": l2_names,
            "l3_names": l3_names,
            "soft_names": soft_names
        }
    )


# ------------------- Delete requirement -------------------
@router.get("/requirement/{req_id}/delete")
def delete_requirement(req_id: int, db: Session = Depends(get_db)):
    requirement = db.query(models.Requirement).filter(models.Requirement.id == req_id).first()
    if requirement:
        db.delete(requirement)
        db.commit()
    return RedirectResponse("/requirements", status_code=303)


# ------------------- Edit requirement form -------------------
@router.get("/requirement/{req_id}/edit")
def edit_requirement_form(req_id: int, request: Request, db: Session = Depends(get_db)):
    requirement = db.query(models.Requirement).filter(models.Requirement.id == req_id).first()
    if not requirement:
        return RedirectResponse("/requirements", status_code=303)

    skills = db.query(models.Skill).all()
    return templates.TemplateResponse(
        "requirement_edit.html",
        {"request": request, "requirement": requirement, "skills": skills, "get_attr": get_attr}
    )


# ------------------- Update requirement submit -------------------
@router.post("/requirement/{req_id}/edit")
def update_requirement(
    req_id: int,
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    l1_skills: List[str] = Form([]),
    l2_skills: List[str] = Form([]),
    l3_skills: List[str] = Form([]),
    soft_skills: List[str] = Form([]),
    db: Session = Depends(get_db)
):
    requirement = db.query(models.Requirement).filter(models.Requirement.id == req_id).first()
    if not requirement:
        return RedirectResponse("/requirements", status_code=303)

    # Update fields
    requirement.title = title
    requirement.description = description
    requirement.l1_skills = ",".join(l1_skills)
    requirement.l2_skills = ",".join(l2_skills)
    requirement.l3_skills = ",".join(l3_skills)
    requirement.soft_skills = ",".join(soft_skills)

    db.commit()
    db.refresh(requirement)
    return RedirectResponse("/requirements", status_code=303)
