from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from project.database import get_db
from project import models
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="project/templates")

router = APIRouter(tags=["Requirements"])


# Create requirement (form + submit)
@router.get("/requirement")
def requirement_form(request: Request):
    return templates.TemplateResponse("project_form.html", {"request": request})


@router.post("/requirement")
def add_requirement(
    request: Request,
    user_id: int = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    l1_skills: str = Form(...),
    l2_skills: str = Form(...),
    l3_skills: str = Form(...),
    soft_skills: str = Form(...),
    db: Session = Depends(get_db)
):
    requirement = models.Requirement(
        user_id=user_id,
        title=title,
        description=description,
        l1_skills=l1_skills,
        l2_skills=l2_skills,
        l3_skills=l3_skills,
        soft_skills=soft_skills
    )
    db.add(requirement)
    db.commit()
    return RedirectResponse("/requirements", status_code=303)


# Read all requirements
@router.get("/requirements")
def list_requirements(request: Request, db: Session = Depends(get_db)):
    requirements = db.query(models.Requirement).all()
    return templates.TemplateResponse("requirements_list.html", {
        "request": request,
        "requirements": requirements
    })


# Read single requirement (detail page)
@router.get("/requirement/{req_id}")
def view_requirement(req_id: int, request: Request, db: Session = Depends(get_db)):
    requirement = db.query(models.Requirement).filter(models.Requirement.id == req_id).first()
    return templates.TemplateResponse("requirement_detail.html", {
        "request": request,
        "requirement": requirement
    })


# Update requirement
@router.get("/requirement/{req_id}/edit")
def edit_requirement_form(req_id: int, request: Request, db: Session = Depends(get_db)):
    requirement = db.query(models.Requirement).filter(models.Requirement.id == req_id).first()
    return templates.TemplateResponse("edit_requirement.html", {
        "request": request,
        "requirement": requirement
    })


@router.post("/requirement/{req_id}/edit")
def update_requirement(
    req_id: int,
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    l1_skills: str = Form(...),
    l2_skills: str = Form(...),
    l3_skills: str = Form(...),
    soft_skills: str = Form(...),
    db: Session = Depends(get_db)
):
    requirement = db.query(models.Requirement).filter(models.Requirement.id == req_id).first()
    if requirement:
        requirement.title = title
        requirement.description = description
        requirement.l1_skills = l1_skills
        requirement.l2_skills = l2_skills
        requirement.l3_skills = l3_skills
        requirement.soft_skills = soft_skills
        db.commit()
    return RedirectResponse(f"/requirement/{req_id}", status_code=303)


# Delete requirement
@router.get("/requirement/{req_id}/delete")
def delete_requirement(req_id: int, db: Session = Depends(get_db)):
    requirement = db.query(models.Requirement).filter(models.Requirement.id == req_id).first()
    if requirement:
        db.delete(requirement)
        db.commit()
    return RedirectResponse("/requirements", status_code=303)






@router.get("/project/matches/{requirement_id}")
def project_matches(requirement_id: int, request: Request, db: Session = Depends(get_db)):
    requirement = db.query(models.Requirement).filter(models.Requirement.id == requirement_id).first()
    resumes = db.query(models.Resume).all()

    matches_list = []
    for res in resumes:
        score = calculate_match(res, requirement)
        if score > 0:
            matches_list.append({
                "candidate": res.candidate.user.name,
                "resume_id": res.id,
                "score": score
            })

    return templates.TemplateResponse(
        "project_matches.html",
        {"request": request, "requirement": requirement, "matches": matches_list}
    )



def calculate_match(resume, requirement):
    def overlap(r, p):
        r_set = set(map(int, r.split(","))) if r else set()
        p_set = set(map(int, p.split(","))) if p else set()
        return len(r_set & p_set), len(p_set)
    
    score = 0
    for level, weight in [('l1_skills', 0.5), ('l2_skills', 0.3), ('l3_skills', 0.1), ('soft_skills', 0.1)]:
        match, total = overlap(getattr(resume, level), getattr(requirement, level))
        if total: score += weight * (match / total)
    return round(score * 100, 2)
