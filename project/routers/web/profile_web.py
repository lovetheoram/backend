from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from project.database import get_db
from project import models
from fastapi.templating import Jinja2Templates
from datetime import datetime

templates = Jinja2Templates(directory="project/templates")
router = APIRouter(tags=["Profiles Web"])

# ----------------- Candidate Profile -----------------
@router.get("/candidate/profile")
def candidate_profile_form(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    profile = db.query(models.CandidateProfile).filter_by(user_id=user_id).first()
    user = db.query(models.User).filter_by(id=user_id).first()
    return templates.TemplateResponse(
        "candidate_profile_form.html",
        {"request": request, "profile": profile, "user": user}
    )


@router.post("/candidate/profile")
def edit_candidate_profile(
    request: Request,
    phone: str = Form(...),
    location: str = Form(...),
    is_free: bool = Form(False),
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    profile = db.query(models.CandidateProfile).filter_by(user_id=user_id).first()
    if not profile:
        profile = models.CandidateProfile(user_id=user_id)
        db.add(profile)

    profile.phone = phone
    profile.location = location
    profile.is_free = is_free
    profile.updated_at = datetime.utcnow()
    db.commit()
    return RedirectResponse("/candidate/public/{}".format(user_id), status_code=303)


# ----------------- Project Profile -----------------
@router.get("/project/profile")
def project_profile_form(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    profile = db.query(models.ProjectProfile).filter_by(project_id=user_id).first()
    user = db.query(models.User).filter_by(id=user_id).first()
    return templates.TemplateResponse(
        "project_profile_form.html",
        {"request": request, "profile": profile, "user": user}
    )


@router.post("/project/profile")
def edit_project_profile(
    request: Request,
    contact_person: str = Form(...),
    location: str = Form(...),
    is_active: bool = Form(True),
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    profile = db.query(models.ProjectProfile).filter_by(project_id=user_id).first()
    if not profile:
        profile = models.ProjectProfile(project_id=user_id)
        db.add(profile)

    profile.contact_person = contact_person
    profile.location = location
    profile.is_active = is_active
    profile.updated_at = datetime.utcnow()
    db.commit()
    return RedirectResponse(f"/project/public/{user_id}", status_code=303)


# ----------------- Public Views -----------------
@router.get("/candidate/public/{candidate_id}")
def public_candidate_profile(candidate_id: int, request: Request, db: Session = Depends(get_db)):
    profile = db.query(models.CandidateProfile).filter_by(id=candidate_id).first()
    if not profile:
        return RedirectResponse("/", status_code=303)

    user = db.query(models.User).filter_by(id=profile.user_id).first()
    return templates.TemplateResponse(
        "candidate_public_profile.html",
        {"request": request, "profile": profile, "user": user}
    )


@router.get("/project/public/{project_id}")
def public_project_profile(project_id: int, request: Request, db: Session = Depends(get_db)):
    profile = db.query(models.ProjectProfile).filter_by(project_id=project_id).first()
    if not profile:
        return RedirectResponse("/", status_code=303)

    user = db.query(models.User).filter_by(id=project_id).first()
    return templates.TemplateResponse(
        "project_public_profile.html",
        {"request": request, "profile": profile, "user": user}
    )
