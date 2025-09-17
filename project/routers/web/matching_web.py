from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session
from project.database import get_db
from project import models
from fastapi.templating import Jinja2Templates

templates=Jinja2Templates(directory="project/templates")

router = APIRouter(tags=["Matching Web"])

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

@router.get("/matches")
def show_matches(request: Request, db: Session = Depends(get_db)):
    resumes = db.query(models.Resume).all()
    requirements = db.query(models.Requirement).all()
    matches_list = []

    for req in requirements:
        for res in resumes:
            score = calculate_match(res, req)
            if score > 0:
                matches_list.append({
                    "requirement": req.title,
                    "candidate": res.candidate.user.name,
                    "score": score
                })

    return templates.TemplateResponse("matches.html", {"request": request, "matches": matches_list})
