from fastapi import FastAPI, Request
from App.routers import auth, crud, access
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()

import os
from fastapi.staticfiles import StaticFiles

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(BASE_DIR, "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")
template_dir = os.path.join(BASE_DIR, "templates")
templates = Jinja2Templates(directory=template_dir)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("test1.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.get("/activity", response_class=HTMLResponse)
async def activity(request: Request):
    return templates.TemplateResponse("activity.html", {"request": request})
# @app.get("/user", response_class=HTMLResponse)
# async def register_page(request: Request):
#     return templates.TemplateResponse("test1.html", {"request": request})

app.include_router(auth.router)
app.include_router(crud.router)
app.include_router(access.router)