from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from project.database import get_db
from project import models
from fastapi.templating import Jinja2Templates

templates=Jinja2Templates(directory="project/templates")

router = APIRouter(tags=["Candidates Web"])

@router.get("/resume")
def resume_form(request: Request):
    return templates.TemplateResponse("resume_form.html", {"request": request})

@router.post("/resume")
def add_resume_web(
    request: Request,
    candidate_id: int = Form(...),
    summary: str = Form(...),
    education: str = Form(...),
    experience_years: int = Form(...),
    projects: str = Form(...),
    certifications: str = Form(...),
    l1_skills: str = Form(...),
    l2_skills: str = Form(...),
    l3_skills: str = Form(...),
    soft_skills: str = Form(...),
    db: Session = Depends(get_db)
):
    resume = models.Resume(
        candidate_id=candidate_id,
        summary=summary,
        education=education,
        experience_years=experience_years,
        projects=projects,
        certifications=certifications,
        l1_skills=l1_skills,
        l2_skills=l2_skills,
        l3_skills=l3_skills,
        soft_skills=soft_skills
    )
    db.add(resume)
    db.commit()
    return RedirectResponse("/resume", status_code=303)



@router.get("/candidate/matches")
def candidate_matches(request: Request, db: Session = Depends(get_db)):
    # Example: Assume current logged in candidate id = 1
    # Later you’ll replace with session/cookie
    current_user_id = 1  
    
    resume = db.query(models.Resume).filter(models.Resume.candidate_id == current_user_id).first()
    requirements = db.query(models.Requirement).all()

    matches_list = []
    for req in requirements:
        score = calculate_match(resume, req)
        if score > 0:
            matches_list.append({
                "requirement": req.title,
                "project_owner": req.project.owner.name,  # assuming Requirement -> Project -> User
                "score": score,
                "requirement_id": req.id
            })

    return templates.TemplateResponse(
        "candidate_matches.html",
        {"request": request, "matches": matches_list, "resume": resume}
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
