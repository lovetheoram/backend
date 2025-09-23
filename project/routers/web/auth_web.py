from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from project.database import get_db
from project import models

from passlib.hash import bcrypt
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

templates=Jinja2Templates(directory="project/templates")

router = APIRouter(tags=["Auth Web"])

# Signup form
@router.get("/signup", response_class=HTMLResponse)
def signup_form(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})



# Signup POST
@router.post("/signup")
def signup(
    request: Request,
    user_id: int = Form(...),          # numeric username / employee id
    name: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    db: Session = Depends(get_db)
):
    # Check duplicate user_id
    existing = db.query(models.User).filter(models.User.id == user_id).first()
    if existing:
        return templates.TemplateResponse("signup.html", {"request": request, "error": "User ID already exists."})

    hashed_password = bcrypt.hash(password)
    user = models.User(id=user_id, name=name, password_hash=hashed_password, role=role)
    db.add(user)

    # ✅ Create a blank CandidateProfile immediately
    candidateProfile = models.CandidateProfile(user_id=user_id, phone="", location="")
    projectProfile = models.ProjectProfile(project_id=user_id, contact_person="", location="")

    db.add(candidateProfile)
    db.add(projectProfile)

    
    db.commit()
    return RedirectResponse("/login", status_code=303)

# Login form
@router.get("/login")
def login_form(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
def login(
    request: Request,
    user_id: int = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user or not bcrypt.verify(password, user.password_hash):
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid ID or password."})

    # ✅ Save user_id in session
    request.session["user_id"] = user.id

    return RedirectResponse("/dashboard", status_code=303)


@router.get("/dashboard")
def dashboard(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")  # ✅ retrieve from session
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    user = db.query(models.User).filter(models.User.id == user_id).first()
    return templates.TemplateResponse("dashboard.html", {"request": request, "user": user})


@router.get("/logout")
def logout(request: Request):
    request.session.clear()  # ✅ remove everything from session
    return RedirectResponse("/login", status_code=303)
