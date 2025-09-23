from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session
from project.database import get_db
from project import models
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="project/templates")
router = APIRouter(tags=["Matching Web"])


def calculate_match(resume, requirement):
    """Weighted skill match between a resume and a requirement"""
    def overlap(r, p):
        r_set = set(map(int, r.split(","))) if r else set()
        p_set = set(map(int, p.split(","))) if p else set()
        return len(r_set & p_set), len(p_set)

    score = 0
    for level, weight in [
        ('l1_skills', 0.5),
        ('l2_skills', 0.3),
        ('l3_skills', 0.1),
        ('soft_skills', 0.1)
    ]:
        match, total = overlap(getattr(resume, level, ''), getattr(requirement, level, ''))
        if total:
            score += weight * (match / total)
    return round(score * 100, 2)


@router.get("/project/matches")
def my_project_matches(request: Request, db: Session = Depends(get_db)):
    # Get current logged-in project owner ID
    current_user_id = request.session.get("user_id")
    if not current_user_id:
        return {"error": "User not logged in"}

    # Fetch only this project owner's requirements
    project_owner = db.query(models.User).filter(models.User.id == current_user_id, models.User.role == "project_owner").first()
    if not project_owner:
        return {"error": "Current user is not a project owner"}

    requirements = project_owner.requirements
    data = []

    for req in requirements:
        req_data = {
            "requirement_title": req.title,
            "requirement_id": req.id,
            "candidates": []
        }

        # For each candidate resume
        resumes = db.query(models.Resume).all()
        for res in resumes:
            score = calculate_match(res, req)
            if score > 0:
                req_data["candidates"].append({
                    "candidate_name": res.candidate.user.name,
                    "candidate_id": res.candidate.id,
                    "score": score
                })

        # Only include requirement if at least one candidate matches
        if req_data["candidates"]:
            req_data["candidates"].sort(key=lambda x: x["score"], reverse=True)
            data.append(req_data)

    return templates.TemplateResponse(
        "project_matches.html",
        {"request": request, "requirements": data, "project_name": project_owner.name}
    )
