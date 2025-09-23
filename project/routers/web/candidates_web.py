


from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from project.database import get_db
from project import models
from fastapi.templating import Jinja2Templates
from typing import List

templates = Jinja2Templates(directory="project/templates")
router = APIRouter(tags=["Candidates Web"])

def get_attr(obj, attr_name):
    return getattr(obj, attr_name, '') or ''


@router.get("/resume")
def resume_form(request: Request, db: Session = Depends(get_db)):
    """
    Show the resume form.
    - If the user already has a resume, prefill it for editing.
    - Otherwise show an empty form for creating a new one.
    """
    user_id = request.session.get("user_id")
    print(user_id)
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    # Candidate details
    candidate = db.query(models.CandidateProfile).filter_by(user_id=user_id).first()
    print(candidate)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    # Existing resume (if any)
    resume = db.query(models.Resume).filter_by(candidate_id=user_id).first()

    # All skills for the datalist
    skills = db.query(models.Skill).all()

    return templates.TemplateResponse("resume_form.html", {
        "request": request,
        "candidate": candidate,
        "skills": skills,
        "resume":resume,
        "get_attr":get_attr
    })


@router.post("/resume")
async def save_resume(
    request: Request,
    summary: str = Form(...),
    education: str = Form(...),
    experience_years: int = Form(...),
    projects: str = Form(...),
    certifications: str = Form(...),
    l1_skills: List[str] = Form([]),
    l2_skills: List[str] = Form([]),
    l3_skills: List[str] = Form([]),
    soft_skills: List[str] = Form([]),
    db: Session = Depends(get_db)
):
    """
    Create a new resume if none exists, otherwise update the existing one.
    Skills are passed as list of strings and stored as comma-separated values.
    """
    user_id = request.session.get("user_id")

    print(user_id)
    print(l1_skills)
    
    form_data = await request.form()
    print("Raw form data:", dict(form_data))
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    candidate = db.query(models.CandidateProfile).filter_by(user_id=user_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    # Convert skill lists to comma-separated strings
    l1_skills_str = ",".join(l1_skills)
    l2_skills_str = ",".join(l2_skills)
    l3_skills_str = ",".join(l3_skills)
    soft_skills_str = ",".join(soft_skills)

    # Check if resume already exists
    resume = db.query(models.Resume).filter_by(candidate_id=user_id).first()

    if resume:
        # Update existing resume
        resume.summary = summary
        resume.education = education
        resume.experience_years = experience_years
        resume.projects = projects
        resume.certifications = certifications
        resume.l1_skills = l1_skills_str
        resume.l2_skills = l2_skills_str
        resume.l3_skills = l3_skills_str
        resume.soft_skills = soft_skills_str
    else:
        # Create new resume
        resume = models.Resume(
            candidate_id=user_id,
            summary=summary,
            education=education,
            experience_years=experience_years,
            projects=projects,
            certifications=certifications,
            l1_skills=l1_skills_str,
            l2_skills=l2_skills_str,
            l3_skills=l3_skills_str,
            soft_skills=soft_skills_str
        )
        db.add(resume)

    db.commit()
    return RedirectResponse("/resume/{}".format(user_id), status_code=303)


from fastapi import HTTPException

@router.get("/resume/{candidate_id}")
def public_resume_view(candidate_id: int, request: Request, db: Session = Depends(get_db)):
    """
    Public read-only resume page.
    Anyone with the URL can view the resume.
    """

    # Fetch resume
    resume = db.query(models.Resume).filter_by(candidate_id=candidate_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Load all skills into dict {id: name}
    all_skills = {str(skill.id): skill.name for skill in db.query(models.Skill).all()}

    # Helper to map CSV of IDs → skill names
    def ids_to_names(csv_ids: str) -> str:
        if not csv_ids:
            return ""
        return ", ".join(all_skills.get(i.strip(), f"[Unknown:{i}]") for i in csv_ids.split(",") if i.strip())

    # Map skills to names
    l1_names = ids_to_names(resume.l1_skills)
    l2_names = ids_to_names(resume.l2_skills)
    l3_names = ids_to_names(resume.l3_skills)
    soft_names = ids_to_names(resume.soft_skills)

    return templates.TemplateResponse("public_resume.html", {
        "request": request,
        "resume": resume,
        "l1_names": l1_names,
        "l2_names": l2_names,
        "l3_names": l3_names,
        "soft_names": soft_names
    })



@router.get("/candidate/matches")
def candidate_matches(request: Request, db: Session = Depends(get_db)):
    # Example: Assume current logged in candidate id = 1
    # Later you’ll replace with session/cookie
    current_user_id = request.session.get("user_id")
    
    resume = db.query(models.Resume).filter(models.Resume.candidate_id == current_user_id).first()
    requirements = db.query(models.Requirement).all()
    print(requirements,"    this is the req")
    matches_list = []
    for req in requirements:
        print(req.id)
        score = calculate_match(resume, req)
        if score > 0:
            matches_list.append({
                "title": req.title,
                "test_link":"https://link.com"
               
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
