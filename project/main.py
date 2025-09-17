from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from project.routers.web import auth_web,candidates_web,projects_web,matching_web
from project.database import Base,engine
from starlette.middleware.sessions import SessionMiddleware

from fastapi import Request
from fastapi.responses import HTMLResponse
Base.metadata.drop_all(bind=engine)


Base.metadata.create_all(bind=engine)



app=FastAPI()
app.add_middleware(SessionMiddleware, secret_key="supersecret123")

templates=Jinja2Templates(directory="project/templates")
app.mount("/static",StaticFiles(directory="project/static"),name="static")


# Routers
app.include_router(auth_web.router)
app.include_router(candidates_web.router)
app.include_router(projects_web.router)
app.include_router(matching_web.router)


# @app.get("/", response_class=HTMLResponse)
# def home(request: Request):
#     return templates.TemplateResponse("index.html", {"request": request})

@app.get("/")
def home():
    return {"message":"Candidate-Project Matching system is running.."}